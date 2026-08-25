import { describe, expect, it } from 'vitest'
import { useWorkspaceStore } from '@/stores/workspaceStore'
import type { Workspace } from '@/types'

const sampleWorkspace = (id: number, name: string): Workspace => ({
  id,
  name,
  description: '',
  is_archived: false,
  member_count: 1,
  current_user_role: 'OWNER',
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
})

describe('workspaceStore', () => {
  it('auto-selects first workspace when none is valid', () => {
    useWorkspaceStore.getState().resetUserState()
    useWorkspaceStore.getState().ensureCurrentWorkspace([
      sampleWorkspace(1, 'Alpha'),
      sampleWorkspace(2, 'Beta'),
    ])
    expect(useWorkspaceStore.getState().currentWorkspace?.id).toBe(1)
  })

  it('keeps valid persisted workspace when still accessible', () => {
    useWorkspaceStore.getState().resetUserState()
    useWorkspaceStore.getState().setCurrentWorkspace(sampleWorkspace(2, 'Beta'))
    useWorkspaceStore.getState().ensureCurrentWorkspace([
      sampleWorkspace(1, 'Alpha'),
      sampleWorkspace(2, 'Beta'),
    ])
    expect(useWorkspaceStore.getState().currentWorkspace?.id).toBe(2)
  })

  it('clears user state on reset', () => {
    useWorkspaceStore.getState().setCurrentWorkspace(sampleWorkspace(1, 'Alpha'))
    useWorkspaceStore.getState().resetUserState()
    expect(useWorkspaceStore.getState().currentWorkspace).toBeNull()
    expect(useWorkspaceStore.getState().workspaces).toEqual([])
  })
})
