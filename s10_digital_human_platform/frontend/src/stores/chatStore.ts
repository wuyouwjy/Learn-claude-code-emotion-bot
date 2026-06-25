/** s10 — 聊天状态管理（Zustand） */
import { create } from 'zustand';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  emotion?: string;
  plan?: Record<string, unknown>;
  timestamp: string;
}

interface ChatState {
  messages: Message[];
  loading: boolean;
  addMessage: (msg: Omit<Message, 'id' | 'timestamp'>) => void;
  setLoading: (v: boolean) => void;
  clearMessages: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  messages: [
    {
      id: '1',
      role: 'assistant',
      content: '你好！我是 04EmotionBot s10，一个可视化数字人平台。有什么可以帮你的？',
      timestamp: new Date().toISOString(),
    },
  ],
  loading: false,

  addMessage: (msg) =>
    set((s) => ({
      messages: [
        ...s.messages,
        { ...msg, id: Date.now().toString(), timestamp: new Date().toISOString() },
      ],
    })),

  setLoading: (v) => set({ loading: v }),

  clearMessages: () =>
    set({
      messages: [
        {
          id: '1',
          role: 'assistant',
          content: '对话已清空。有什么可以帮你的？',
          timestamp: new Date().toISOString(),
        },
      ],
    }),
}));
