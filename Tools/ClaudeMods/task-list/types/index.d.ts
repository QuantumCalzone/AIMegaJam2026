/** A Code session whose title or name names the task (`T18: ...`, `t18-...`). */
export type SessionRef = {
  id: string
  title: string
  isRunning: boolean
  link?: string
  lastActivityAt?: string
}

/** The Claim cell of a task: `studio 2026-11-17 14:05`, the computer and the UTC time. */
export type Claim = {
  computer: string
  /** The claim's time in ms, when the cell has one. */
  at?: number
  /** Older than the claim timeout in CLAUDE.md: the task is free again. */
  isTimedOut?: boolean
}

/** One line of tasks/index.md. */
export type OpenTask = {
  id: string
  title: string
  /** `todo`, `in progress`, `checking`, `blocked` or `needs rework`, as the index says. */
  status: string
  priority?: number
  /** The tasks of its "Depends on" that are still open. */
  waitsFor: string[]
  claim?: Claim
  /** A blocked task's question in waiting-on-you.md. */
  question?: string
  sessions: SessionRef[]
}

/** One line of tasks/archive.md. */
export type DoneTask = {
  id: string
  title: string
  /** `done` or `cancelled`. */
  result: string
  date: string
}

export type Snapshot = {
  /** In the order of their priority. */
  open: OpenTask[]
  /** Newest first, as the archive lists them. */
  done: DoneTask[]
  updatedAt: number
  /** Where the index was read: `origin/dev`, or a folder when there is no dev. */
  source?: string
  error?: string
  sessionsError?: string
}

declare module 'claude-code' {
  interface PluginState {
    'task-list': {
      snapshot: Shaped<Snapshot>
      isDoneOpen: boolean
    }
  }
}
