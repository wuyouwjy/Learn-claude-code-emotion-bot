/** s10 — 全局应用状态（Zustand） */
import { create } from 'zustand';

interface AppState {
  currentPersona: string;
  currentPersonaEmoji: string;
  currentEmotion: string;
  llmMode: string;
  darkMode: boolean;
  proactiveMode: boolean;

  setPersona: (name: string, emoji: string) => void;
  setEmotion: (emotion: string) => void;
  setLLMMode: (mode: string) => void;
  toggleDarkMode: () => void;
  toggleProactive: () => void;
}

export const useAppStore = create<AppState>((set) => ({
  currentPersona: '温柔陪伴型',
  currentPersonaEmoji: '🌸',
  currentEmotion: 'neutral',
  llmMode: 'mock',
  darkMode: true,
  proactiveMode: false,

  setPersona: (name, emoji) => set({ currentPersona: name, currentPersonaEmoji: emoji }),
  setEmotion: (emotion) => set({ currentEmotion: emotion }),
  setLLMMode: (mode) => set({ llmMode: mode }),
  toggleDarkMode: () => set((s) => ({ darkMode: !s.darkMode })),
  toggleProactive: () => set((s) => ({ proactiveMode: !s.proactiveMode })),
}));
