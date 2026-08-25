import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { Workspace } from '@/types'

interface WorkspaceState {
  workspaces: Workspace[]
  currentWorkspace: Workspace | null
  setWorkspaces: (workspaces: Workspace[]) => void
  setCurrentWorkspace: (workspace: Workspace | null) => void
  ensureCurrentWorkspace: (workspaces: Workspace[]) => void
  updateWorkspaceInList: (workspace: Workspace) => void
  removeWorkspaceFromList: (id: number) => void
  resetUserState: () => void
}

export const useWorkspaceStore = create<WorkspaceState>()(
  persist(
    (set) => ({
      workspaces: [],
      currentWorkspace: null,

      setWorkspaces: (workspaces) => set({ workspaces }),

      setCurrentWorkspace: (workspace) => set({ currentWorkspace: workspace }),

      ensureCurrentWorkspace: (workspaces) => {
        set((state) => {
          const persisted = state.currentWorkspace
          const validPersisted = persisted
            ? workspaces.find((w) => w.id === persisted.id) ?? null
            : null
          const currentWorkspace = validPersisted ?? workspaces[0] ?? null
          return { workspaces, currentWorkspace }
        })
      },

      updateWorkspaceInList: (workspace) =>
        set((state) => ({
          workspaces: state.workspaces.map((w) => (w.id === workspace.id ? workspace : w)),
          currentWorkspace:
            state.currentWorkspace?.id === workspace.id ? workspace : state.currentWorkspace,
        })),

      removeWorkspaceFromList: (id) =>
        set((state) => ({
          workspaces: state.workspaces.filter((w) => w.id !== id),
          currentWorkspace: state.currentWorkspace?.id === id ? null : state.currentWorkspace,
        })),

      resetUserState: () => set({ workspaces: [], currentWorkspace: null }),
    }),
    {
      name: 'collabhub-workspace',
      partialize: (state) => ({
        currentWorkspace: state.currentWorkspace,
      }),
    },
  ),
)
