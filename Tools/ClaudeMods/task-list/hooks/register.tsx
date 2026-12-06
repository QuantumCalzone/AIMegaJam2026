import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Claim, DoneTask, OpenTask, SessionRef, Snapshot } from '../types'

// The tasks of tasks/index.md in a pane beside the chat: the open tasks in the
// order of their priority, each with its status, the computer that claims it
// and the open tasks it waits for, and the finished tasks of tasks/archive.md
// as one collapsed line. A click on a task opens the Code session whose title
// names it.

type Engine = EngineInterface

const PANE = 'task-list'
const TITLE = 'Tasks'
const INDEX = 'tasks/index.md'
const ARCHIVE = 'tasks/archive.md'
const QUESTIONS = 'waiting-on-you.md'
const RULES = 'CLAUDE.md'
// Tracker changes go straight to dev (CLAUDE.md, rule 4), and a folder on a
// task branch holds an old copy of the list. So the pane reads dev as this
// computer last fetched it, and a folder's copy only when there is no dev.
const BRANCH = 'origin/dev'
const TICK_MS = 20_000
// "Claim timeout" in CLAUDE.md's Settings, when the pane can't read it.
const DEFAULT_TIMEOUT_MS = 2 * 60 * 60 * 1000
const GIT_ENV = { GIT_TERMINAL_PROMPT: '0' }

const EMPTY: Snapshot = { open: [], done: [], updatedAt: 0 }
const snapshot = atom({ plugin: 'task-list', key: 'snapshot' } as const, EMPTY, {
  shape: 'snapshot-2',
})
const isDoneOpen = atom({ plugin: 'task-list', key: 'isDoneOpen' } as const, false)

// Module state: lost on a reload, and rebuilt by the refresh at session.start.
let isBusy = false
// The repo folder of each session folder: found once, as it does not move.
const repoRoots = new Map<string, string>()

const clean = (text: string) =>
  text
    .replace(/\*\*/g, '')
    .replace(/`/g, '')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .trim()

// The rows of the first Markdown table in a file, each keyed by its column's
// name in the header row, in lowercase. Cells split on each | that no \ escapes.
function parseTable(text: string) {
  const rows: Record<string, string>[] = []
  let header: string[] | undefined
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim()
    if (!line.startsWith('|')) {
      if (header) break
      continue
    }
    const cells = line
      .replace(/^\|/, '')
      .replace(/(?<!\\)\|$/, '')
      .split(/(?<!\\)\|/)
      .map(cell => cell.trim().replace(/\\\|/g, '|'))
    if (!header) {
      header = cells.map(cell => clean(cell).toLowerCase())
      continue
    }
    if (cells.every(cell => /^:?-+:?$/.test(cell))) continue
    rows.push(Object.fromEntries(header.map((name, i) => [name, cells[i] ?? ''])))
  }
  return rows
}

const taskId = (cell: string | undefined) => /\bT\d+\b/.exec(cell ?? '')?.[0]

// "studio 2026-11-17 14:05": the computer's name, then the time in UTC.
function parseClaim(cell: string, now: number, timeoutMs: number): Claim | undefined {
  const claim = clean(cell)
  if (claim === '') return undefined
  const m = /^(.*?)\s*(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})(?:\s*UTC)?$/i.exec(claim)
  if (!m) return { computer: claim }
  const at = Date.UTC(+m[2]!, +m[3]! - 1, +m[4]!, +m[5]!, +m[6]!)
  return { computer: m[1] || '?', at, isTimedOut: now - at > timeoutMs }
}

const UNIT_MS: Record<string, number> = { minute: 60_000, hour: 3_600_000, day: 86_400_000 }

// "- Claim timeout: 2 hours" in the Settings of CLAUDE.md.
function parseTimeout(text: string | undefined) {
  const m = /Claim timeout:\s*(\d+(?:\.\d+)?)\s*(minute|hour|day)/i.exec(text ?? '')
  const unit = m ? UNIT_MS[(m[2] ?? '').toLowerCase()] : undefined
  return m && unit ? Number(m[1]) * unit : DEFAULT_TIMEOUT_MS
}

// "### T123: the question" in waiting-on-you.md.
function parseQuestions(text: string | undefined) {
  const questions = new Map<string, string>()
  for (const m of (text ?? '').matchAll(/^### (T\d+):\s*(.+)$/gm)) {
    if (m[1] && m[2]) questions.set(m[1], clean(m[2]))
  }
  return questions
}

// The repo folder: the first path `git worktree list` prints. The session's
// folder stands in when git can't say.
async function repoRoot($: Engine, root: string) {
  const known = repoRoots.get(root)
  if (known !== undefined) return known
  try {
    const ran = await $.process.run(['git', 'worktree', 'list', '--porcelain'], {
      cwd: root,
      timeoutMs: 15_000,
      env: GIT_ENV,
    })
    if (ran.exitCode !== 0) return root
    // A bare repository is listed first, with a `bare` line, and has no files.
    const main = ran.stdout.split(/\r?\n\r?\n/).find(block => !/^bare$/m.test(block))
    const found = main && /^worktree (.+)$/m.exec(main)?.[1]?.trim()
    if (!found) return root
    repoRoots.set(root, found)
    return found
  } catch {
    return root
  }
}

// A tracker file as dev has it. With no dev (or no such file there), the
// session folder's copy, then the repo folder's.
async function readTracker($: Engine, root: string, places: string[], path: string) {
  try {
    const ran = await $.process.run(['git', 'show', `${BRANCH}:${path}`], {
      cwd: root,
      timeoutMs: 15_000,
      env: GIT_ENV,
    })
    if (ran.exitCode === 0 && !ran.isStdoutTruncated) return { text: ran.stdout, source: BRANCH }
  } catch {
    // The folders below stand in.
  }
  for (const place of places) {
    const text = await $.fs.read(`${place}/${path}`).catch(() => undefined)
    if (text !== undefined) return { text, source: place }
  }
  return undefined
}

const isWindowsPath = (path: string) => /^[A-Za-z]:[\\/]/.test(path) || path.includes('\\')

const samePath = (a: string, b: string) =>
  a.replace(/\\/g, '/').replace(/\/+$/, '').toLowerCase() ===
  b.replace(/\\/g, '/').replace(/\/+$/, '').toLowerCase()

const textOf = (result: { content: { text?: string }[] }) =>
  result.content.map(block => block.text ?? '').join('\n')

type SessionRow = {
  sessionId: string
  title?: string
  name?: string
  isRunning?: boolean
  link?: string
  lastActivityAt?: string
}

// The desktop app's other sessions, each filed under every task its title
// (`T18: ...`) or its name (`t18-...`) names.
async function readSessions($: Engine) {
  const byTask = new Map<string, SessionRef[]>()
  const result = await $.mcp.call('ccd_session_mgmt', 'list_sessions', { limit: 100 })
  const text = textOf(result)
  if (result.isError) throw new Error(text || 'list_sessions failed')
  const rows = JSON.parse(text) as SessionRow[]
  for (const row of rows) {
    const ids = new Set<string>()
    for (const m of (row.title ?? '').matchAll(/\bT(\d+)\b/g)) ids.add(`T${m[1]}`)
    const named = /^t(\d+)(?:-|$)/i.exec(row.name ?? '')
    if (named) ids.add(`T${named[1]}`)
    const ref: SessionRef = {
      id: row.sessionId,
      title: row.title ?? row.name ?? row.sessionId,
      isRunning: row.isRunning === true,
      link: row.link,
      lastActivityAt: row.lastActivityAt,
    }
    for (const id of ids) byTask.set(id, [...(byTask.get(id) ?? []), ref])
  }
  for (const list of byTask.values()) {
    list.sort(
      (a, b) =>
        Number(b.isRunning) - Number(a.isRunning) ||
        (b.lastActivityAt ?? '').localeCompare(a.lastActivityAt ?? ''),
    )
  }
  return byTask
}

async function refresh($: Engine, options: { fetch?: boolean } = {}) {
  if (isBusy) return
  isBusy = true
  try {
    const root = await $.session.root()
    // Only a press on Refresh fetches: an agent's own `git fetch` at the start
    // of a run could clash with one on a timer.
    if (options.fetch) {
      await $.process
        .run(['git', 'fetch', '--quiet', 'origin', 'dev'], { cwd: root, timeoutMs: 30_000, env: GIT_ENV })
        .catch(() => undefined)
    }
    const repo = await repoRoot($, root)
    const places = samePath(root, repo) ? [root] : [root, repo]
    const index = await readTracker($, root, places, INDEX)
    if (index === undefined) {
      const error = `No ${INDEX} on ${BRANCH} or in ${places.join(' or in the repo folder ')}.`
      await update($, snapshot, old => ({ ...old, error, updatedAt: Date.now() }))
      return
    }
    const [archive, questionsFile, rules] = await Promise.all(
      [ARCHIVE, QUESTIONS, RULES].map(path => readTracker($, root, places, path)),
    )
    let sessions = new Map<string, SessionRef[]>()
    let sessionsError: string | undefined
    try {
      sessions = await readSessions($)
    } catch (err) {
      sessionsError = err instanceof Error ? err.message : String(err)
    }

    const now = Date.now()
    const timeoutMs = parseTimeout(rules?.text)
    const questions = parseQuestions(questionsFile?.text)
    const rows = parseTable(index.text).filter(row => taskId(row.id) !== undefined)
    const openIds = new Set(rows.map(row => taskId(row.id)!))
    const open: OpenTask[] = rows.map(row => {
      const id = taskId(row.id)!
      const priority = Number.parseFloat(clean(row.priority ?? ''))
      // A task that is no longer in the index is finished (CLAUDE.md).
      const deps = [...new Set([...(row['depends on'] ?? '').matchAll(/\bT\d+\b/g)].map(m => m[0]))]
      return {
        id,
        title: clean(row.title ?? ''),
        status: clean(row.status ?? '').toLowerCase(),
        priority: Number.isFinite(priority) ? priority : undefined,
        waitsFor: deps.filter(dep => dep !== id && openIds.has(dep)),
        claim: parseClaim(row.claim ?? '', now, timeoutMs),
        question: questions.get(id),
        sessions: sessions.get(id) ?? [],
      }
    })
    // The lowest number first; a task with no number last. Ties keep the
    // index's order, as sort is stable.
    open.sort((a, b) => (a.priority ?? Infinity) - (b.priority ?? Infinity))
    const done: DoneTask[] = parseTable(archive?.text ?? '').flatMap(row => {
      const id = taskId(row.id)
      if (id === undefined) return []
      return [
        {
          id,
          title: clean(row.title ?? ''),
          result: clean(row.result ?? '').toLowerCase(),
          date: clean(row.date ?? ''),
        },
      ]
    })
    await update($, snapshot, () => ({
      open,
      done,
      updatedAt: now,
      source: index.source,
      sessionsError,
    }))
  } finally {
    isBusy = false
  }
}

const REFUSED = /refus|not started|ask the user|only (this|sessions)|cannot|can't|unknown|not found/i

// Shows the session in this window's main pane. The app lets a session focus
// only the sessions it started, so for any other the session's own app link
// is handed to the OS, which brings it up in the app.
async function openSession($: Engine, session: SessionRef) {
  let why = ''
  try {
    const result = await $.mcp.call('ccd_window', 'open_session_in', {
      session_id: session.id,
      target: 'focus',
    })
    const text = textOf(result)
    $.ui.log(`open_session_in ${session.id}: ${result.isError ? 'error' : 'ok'}: ${text}`, {
      to: 'debug',
    })
    if (!result.isError && !REFUSED.test(text)) return
    why = text
  } catch (err) {
    why = err instanceof Error ? err.message : String(err)
  }
  if (session.link) {
    const root = await $.session.root()
    const isWindows = isWindowsPath(root)
    const argv = isWindows ? ['cmd', '/c', 'start', '', session.link] : ['open', session.link]
    try {
      const ran = await $.process.run(argv, { timeoutMs: 15_000 })
      if (ran.exitCode === 0) return
      why = ran.stderr.trim() || `exit code ${ran.exitCode}`
    } catch (err) {
      why = err instanceof Error ? err.message : String(err)
    }
  }
  $.ui.toast(`Couldn't open "${session.title}" (${why}). Open it from the sidebar.`)
}

// Each status as the pane says it, and its color. Any other status shows as
// the index writes it.
const STATUS: Record<string, { label: string; color: string }> = {
  todo: { label: 'to do', color: 'inactive' },
  'in progress': { label: 'in progress', color: 'success' },
  checking: { label: 'checking', color: 'suggestion' },
  blocked: { label: 'blocked, waits on you', color: 'warning' },
  'needs rework': { label: 'needs rework', color: 'error' },
}

// A claim counts until the claim timeout; then the task is free again.
const isTaken = (t: OpenTask) => t.claim !== undefined && t.claim.isTimedOut !== true

const claimText = (claim: Claim) =>
  claim.isTimedOut ? `claim by ${claim.computer} timed out` : `claimed by ${claim.computer}`

const clock = (ms: number) => {
  const d = new Date(ms)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'task-list',
      description: 'Show the tasks of tasks/index.md in a pane',
    })
    void $.ui.open({ id: PANE, title: TITLE })
    void refresh($)
    $.clock.every(TICK_MS, () => void refresh($))

    return next(e)
  })

  on('command.run', { command: 'task-list' }, async $ => {
    await $.ui.open({ id: PANE, title: TITLE })
    await refresh($)

    return { text: 'Task list pane opened.' }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Button } = $.ui.resolve(e)
    const snap = await read($, snapshot)
    const isOpen = await read($, isDoneOpen)
    const taken = snap.open.filter(isTaken).length
    const blocked = snap.open.filter(t => t.status === 'blocked').length

    return (
      <Box flexDirection="column" gap={1}>
        <Box flexDirection="row" justifyContent="space-between" alignItems="center">
          <Text dimColor>
            {snap.updatedAt === 0
              ? 'Reading the task list...'
              : `${snap.open.length} open · ${taken} taken · ${blocked} blocked · ${snap.done.length} done`}
          </Text>
          <Button
            key="refresh"
            plain
            dimColor
            label="Refresh"
            onPress={() => void refresh($, { fetch: true })}
          />
        </Box>
        {snap.error !== undefined && <Text color="error">{snap.error}</Text>}

        <Box flexDirection="column" gap={1}>
          {snap.updatedAt > 0 && snap.open.length === 0 && <Text dimColor>No open tasks.</Text>}
          {snap.open.map(t => {
            const status = STATUS[t.status] ?? { label: t.status || 'no status', color: 'inactive' }
            const first = t.sessions[0]
            return (
              <Box key={`open:${t.id}`} flexDirection="column">
                <Button
                  key={`task:${t.id}`}
                  plain
                  onPress={() => {
                    if (first) void openSession($, first)
                    else $.ui.toast(`No session on this computer for ${t.id}.`)
                  }}
                >
                  <Text color={status.color}>●</Text> <Text weight="semibold">{t.id}</Text>{' '}
                  {t.title} <Text color={status.color}>· {status.label}</Text>
                  {t.claim !== undefined && <Text dimColor> · {claimText(t.claim)}</Text>}
                  {t.waitsFor.length > 0 && <Text dimColor> · waits for {t.waitsFor.join(', ')}</Text>}
                </Button>
                {t.question !== undefined && (
                  <Box paddingLeft={2}>
                    <Text dimColor wrap="truncate-end">
                      {t.question}
                    </Text>
                  </Box>
                )}
                {t.sessions.map(s => (
                  <Box key={`row:${t.id}:${s.id}`} paddingLeft={2}>
                    <Button
                      key={`session:${t.id}:${s.id}`}
                      plain
                      dimColor
                      onPress={() => void openSession($, s)}
                    >
                      ↳ {s.title} <Text color={s.isRunning ? 'success' : 'inactive'}>
                        · {s.isRunning ? 'running' : 'idle'}
                      </Text>
                    </Button>
                  </Box>
                ))}
              </Box>
            )
          })}
          {snap.sessionsError !== undefined && (
            <Text color="warning" wrap="truncate-end">
              Sessions unavailable: {snap.sessionsError}
            </Text>
          )}
        </Box>

        <Box flexDirection="column">
          <Button
            key="done-toggle"
            plain
            onPress={() => void update($, isDoneOpen, open => !open)}
          >
            <Text weight="semibold">
              {isOpen ? '▾' : '▸'} Done ({snap.done.length})
            </Text>
          </Button>
          {isOpen &&
            snap.done.map(t => (
              <Box key={`done:${t.id}`} paddingLeft={2}>
                <Text dimColor wrap="truncate-end">
                  <Text strikethrough>
                    {t.id} {t.title}
                  </Text>
                  {t.result !== '' && t.result !== 'done' ? ` · ${t.result}` : ''}
                  {t.date !== '' ? ` · ${t.date}` : ''}
                </Text>
              </Box>
            ))}
        </Box>

        {snap.updatedAt > 0 && (
          <Text size="footnote" dimColor>
            Updated {clock(snap.updatedAt)} from {INDEX}{' '}
            {snap.source === BRANCH ? `on ${BRANCH}` : `in ${snap.source}`}. Refresh fetches dev
            first.
          </Text>
        )}
      </Box>
    )
  })
}
