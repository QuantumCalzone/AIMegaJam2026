import { expect, test } from 'claude-code/testing'
import type { TestBody } from 'claude-code/testing'

const PANE = {
  plugin: 'task-list',
  component: 'Pane',
  requestId: 'task-list',
  props: {
    title: 'Tasks',
    isFocused: false,
    bodyColumns: 60,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 40 },
    view: {},
  },
} as const

// A claim's time, in the index's form: UTC, to the minute.
const ago = (minutes: number) =>
  new Date(Date.now() - minutes * 60_000).toISOString().slice(0, 16).replace('T', ' ')

// The index's form. T25 was added last with the lowest number, so the file's
// order is not the priority order. T31 is finished: it is no longer listed.
const INDEX = [
  '# Open tasks',
  '',
  '- Status: `todo`, `in progress`, `checking`, `blocked` or `needs rework`.',
  '',
  '| ID | Title | Status | Priority | Depends on | Areas | Claim |',
  '|---|---|---|---|---|---|---|',
  '| [T40](T40.md) | Last by priority | todo | 90 | T20, T31 | `Tools/` | |',
  `| [T20](T20.md) | Being built | in progress | 10 | none | \`Content/\` | studio ${ago(30)} |`,
  '| [T21](T21.md) | Needs an answer | blocked | 20 | none | `Docs/` | |',
  `| [T22](T22.md) | Being checked | checking | 30 | none | \`Relay/\` | CyberPower-GXi ${ago(45)} |`,
  `| [T23](T23.md) | A stale claim | in progress | 40 | none | \`Config/\` | studio ${ago(180)} |`,
  '| [T24](T24.md) | Failed its check | needs rework | 50 | T31 | `Graphs/` | |',
  '| [T25](T25.md) | Added later, placed first | todo | 5 | T21 | `Docs/` | |',
  '',
  '| ID | A second table | is not read |',
  '|---|---|---|',
  '| [T99](T99.md) | Not a task | todo |',
].join('\n')

// A folder's copy, from before the claims: never read while dev has the list.
const OLD_INDEX = [
  '| ID | Title | Status | Priority | Depends on | Areas | Claim |',
  '|---|---|---|---|---|---|---|',
  '| [T20](T20.md) | Being built | todo | 10 | none | `Content/` | |',
].join('\n')

const ARCHIVE = [
  '# Finished tasks',
  '',
  '| ID | Title | Result | Date |',
  '|---|---|---|---|',
  '| [T31](../Docs/tasks/T31.md) | Line queue | done | 2026-11-26 |',
  '| [T30](T30.md) | A cut idea | cancelled | 2026-11-20 |',
  '| [T01](T01.md) | Spike one | done | 2026-11-01 |',
].join('\n')

const QUESTIONS = [
  '# Waiting on you',
  '',
  '```',
  '### <ID>: the question in one sentence',
  '```',
  '',
  '## Questions',
  '',
  '### T21: Which color should the logo be?',
  '- Recommended answer: mustard.',
].join('\n')

const RULES = '# Rules\n\n## Settings\n\n- Claim timeout: 2 hours\n- Parallel runs: off\n'

const DEV: Record<string, string> = {
  'tasks/index.md': INDEX,
  'tasks/archive.md': ARCHIVE,
  'waiting-on-you.md': QUESTIONS,
  'CLAUDE.md': RULES,
}

const SESSIONS = [
  { sessionId: 'local_a', title: 'T20: Being built', isRunning: true, link: 'claude://x/local_a' },
  { sessionId: 'local_b', title: 'Rework', name: 't24-rework', isRunning: false },
  { sessionId: 'local_c', title: 'Unrelated chat', isRunning: true },
]

const ran = (stdout: string, exitCode = 0) => ({
  value: { exitCode, stdout, stderr: '', isStdoutTruncated: false, isStderrTruncated: false },
})
// `git worktree list --porcelain`: the repo folder first, then each worktree.
const worktrees = (repo: string, ...others: string[]) =>
  [repo, ...others].map(path => `worktree ${path}\nHEAD 0123abc\nbranch refs/heads/x\n`).join('\n')
const slashes = (path: string) => path.replace(/\\/g, '/')
// `git show origin/dev:<path>`, from a map of dev's files.
const gitShow = (files: Record<string, string>, argv: readonly string[]) => {
  const path = /^origin\/dev:(.+)$/.exec(argv[2] ?? '')?.[1] ?? ''
  const text = files[path]
  return text === undefined ? ran('', 128) : ran(text)
}
const OPEN_ROW = /^● T\d+/

type Surface = 'terminal' | 'desktop' | 'vscode' | 'mobile'

const openPane = async ($: Parameters<TestBody>[0], surface: Surface = 'desktop') => {
  await $.command.run({
    command: 'task-list',
    args: '',
    origin: { kind: 'composer' },
    presentation: { isFullscreen: true, columns: 80 },
  })
  return $.ui.mount({ ...PANE, surface })
}

test('the pane lists the open tasks by priority, and the done ones collapsed, on every surface', async ($, on) => {
  const opened: unknown[] = []
  const toasts: string[] = []
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.log', () => ({ value: undefined }))
  on('ui.toast', (_, e) => {
    toasts.push(String((e as { message?: unknown }).message ?? JSON.stringify(e)))
    return { value: undefined }
  })
  on('session.root', () => ({ value: '/repo' }))
  on('fs.read', (_, e) =>
    slashes(e.path) === '/repo/tasks/index.md' ? { value: OLD_INDEX } : { deny: `ENOENT: ${e.path}` },
  )
  on('fs.list', () => ({ value: [] }))
  on('process.run', (_, e) =>
    e.argv[1] === 'worktree' ? ran(worktrees('/repo')) : e.argv[1] === 'show' ? gitShow(DEV, e.argv) : ran(''),
  )
  on('mcp.call', (_, e) => {
    if (e.tool === 'list_sessions') {
      return { value: { content: [{ type: 'text', text: JSON.stringify(SESSIONS) }], isError: false } }
    }
    opened.push(e.args)
    return { value: { content: [{ type: 'text', text: 'Showing it.' }], isError: false } }
  })

  for (const surface of ['terminal', 'desktop', 'vscode', 'mobile'] as const) {
    const ui = await openPane($, surface)

    // T23's claim is older than the 2 hours of CLAUDE.md, so it is not taken.
    expect((await ui.find({ type: 'Text', text: / open · / }))?.text).toBe(
      '7 open · 2 taken · 1 blocked · 3 done',
    )
    // The order of the priority numbers, each with its status, the computer
    // that claims it and the open tasks it waits for (T31 is finished).
    const rows = await ui.findAll({ type: 'Button', text: OPEN_ROW })
    expect(rows.map(row => row.text)).toEqual([
      '● T25 Added later, placed first · to do · waits for T21',
      '● T20 Being built · in progress · claimed by studio',
      '● T21 Needs an answer · blocked, waits on you',
      '● T22 Being checked · checking · claimed by CyberPower-GXi',
      '● T23 A stale claim · in progress · claim by studio timed out',
      '● T24 Failed its check · needs rework',
      '● T40 Last by priority · to do · waits for T20',
    ])
    // The blocked task's question, from waiting-on-you.md.
    expect((await ui.find({ type: 'Text', text: /logo/ }))?.text).toBe(
      'Which color should the logo be?',
    )
    expect(await ui.find({ type: 'Text', text: /T99|second table/ })).toBeUndefined()

    // Done is one collapsed line until it is pressed, then crossed out.
    expect((await ui.find({ key: 'done-toggle' }))?.text).toBe('▸ Done (3)')
    expect(await ui.find({ type: 'Text', text: /Spike one/ })).toBeUndefined()
    await ui.press({ key: 'done-toggle' })
    expect((await ui.find({ key: 'done-toggle' }))?.text).toBe('▾ Done (3)')
    const spike = await ui.findAll({ type: 'Text', text: /Spike one/ })
    expect(spike.some(row => row.props.strikethrough === true)).toBe(true)
    expect(await ui.find({ type: 'Text', text: 'T30 A cut idea · cancelled · 2026-11-20' })).toBeDefined()
    expect(await ui.find({ type: 'Text', text: 'T01 Spike one · 2026-11-01' })).toBeDefined()
    await ui.press({ key: 'done-toggle' })

    // Sessions sit under the task their title or name names.
    expect(await ui.find({ key: 'session:T24:local_b' })).toBeDefined()
    expect(await ui.find({ key: 'session:T20:local_c' })).toBeUndefined()
    expect(await ui.find({ type: 'Text', text: /on origin\/dev/ })).toBeDefined()

    await ui.press({ key: 'task:T20' })
    await ui.press({ key: 'task:T40' })
    await ui.unmount()
  }

  expect(opened[0]).toEqual({ session_id: 'local_a', target: 'focus' })
  expect(toasts.some(text => text.includes('T40'))).toBe(true)
})

// Without dev (another clone, or no fetch yet), a session in a worktree reads
// the repo folder's copy, the first path `git worktree list` prints, when its
// own folder has none. With no CLAUDE.md, the claim timeout is 2 hours.
test('with no dev, a session in a worktree reads the repo folder', async ($, on) => {
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.log', () => ({ value: undefined }))
  on('session.root', () => ({ value: 'C:\\repo\\.claude\\worktrees\\wt' }))
  on('fs.read', (_, e) => {
    const path = slashes(e.path)
    if (path === 'C:/repo/tasks/index.md') return { value: INDEX }
    if (path === 'C:/repo/tasks/archive.md') return { value: ARCHIVE }
    return { deny: `ENOENT: ${path}` }
  })
  on('fs.list', () => ({ value: [] }))
  on('process.run', (_, e) =>
    e.argv[1] === 'worktree'
      ? ran(worktrees('C:/repo', 'C:/repo/.claude/worktrees/wt'))
      : e.argv[1] === 'show'
        ? gitShow({}, e.argv)
        : ran(''),
  )
  on('mcp.call', () => ({ value: { content: [{ type: 'text', text: '[]' }], isError: false } }))

  const ui = await openPane($)
  expect(await ui.find({ type: 'Text', text: /^No tasks/ })).toBeUndefined()
  expect((await ui.find({ type: 'Text', text: / open · / }))?.text).toBe(
    '7 open · 2 taken · 1 blocked · 3 done',
  )
  expect((await ui.find({ key: 'task:T23' }))?.text).toContain('claim by studio timed out')
  expect(await ui.find({ type: 'Text', text: /in C:\/repo\./ })).toBeDefined()
  await ui.unmount()
})

test('with no list anywhere, the error names every place', async ($, on) => {
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.log', () => ({ value: undefined }))
  on('session.root', () => ({ value: '/elsewhere/wt' }))
  on('fs.read', (_, e) => ({ deny: `ENOENT: ${e.path}` }))
  on('fs.list', () => ({ value: [] }))
  on('process.run', (_, e) =>
    e.argv[1] === 'worktree' ? ran(worktrees('/elsewhere', '/elsewhere/wt')) : ran('', 128),
  )
  on('mcp.call', () => ({ value: { content: [{ type: 'text', text: '[]' }], isError: false } }))

  const ui = await openPane($)
  expect((await ui.find({ type: 'Text', text: /^No tasks/ }))?.text).toBe(
    'No tasks/index.md on origin/dev or in /elsewhere/wt or in the repo folder /elsewhere.',
  )
  await ui.unmount()
})

// An agent fetches at the start of its run, so the pane never fetches on its
// own: only a press on Refresh does.
test('only Refresh fetches dev', async ($, on) => {
  const asked: string[] = []
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.log', () => ({ value: undefined }))
  on('session.root', () => ({ value: '/repo' }))
  on('fs.read', (_, e) => ({ deny: `ENOENT: ${e.path}` }))
  on('fs.list', () => ({ value: [] }))
  on('process.run', (_, e) => {
    asked.push(e.argv.join(' '))
    return e.argv[1] === 'worktree' ? ran(worktrees('/repo')) : e.argv[1] === 'show' ? gitShow(DEV, e.argv) : ran('')
  })
  on('mcp.call', () => ({ value: { content: [{ type: 'text', text: '[]' }], isError: false } }))

  const ui = await openPane($)
  expect(asked).toContain('git show origin/dev:tasks/index.md')
  expect(asked.some(line => line.startsWith('git fetch'))).toBe(false)
  await ui.press({ key: 'refresh' })
  expect(asked).toContain('git fetch --quiet origin dev')
  await ui.unmount()
})
