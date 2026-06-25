/** s10 — Axios API 服务层（所有后端请求的统一出口） */
import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

// ── Chat ──
export async function sendMessage(message: string, mode: 'chat' | 'plan' = 'chat') {
  const { data } = await api.post('/chat', { message, mode });
  return data;
}

export async function sendPlan(task: string, autoExecute = true) {
  const { data } = await api.post('/plan', { task, auto_execute: autoExecute });
  return data;
}

// ── Persona ──
export async function switchPersona(name: string) {
  const { data } = await api.post('/persona/switch', { name });
  return data;
}

export async function getPersonaList() {
  const { data } = await api.get('/persona/list');
  return data;
}

// ── LLM Mode ──
export async function switchLLMMode(mode: string) {
  const { data } = await api.post('/llm/mode', { mode });
  return data;
}

// ── Emotion ──
export async function detectEmotion(text: string) {
  const { data } = await api.post('/emotion/detect', { text });
  return data;
}

export async function getEmotionStats() {
  const { data } = await api.get('/emotion/stats');
  return data;
}

// ── Memory ──
export async function getMemorySummary() {
  const { data } = await api.get('/memory/summary');
  return data;
}

export async function searchMemory(query: string) {
  const { data } = await api.get('/memory/search', { params: { q: query } });
  return data;
}

export async function clearMemory() {
  const { data } = await api.post('/memory/clear');
  return data;
}

// ── Planner ──
export async function getPlannerStatus() {
  const { data } = await api.get('/planner/status');
  return data;
}

// ── Dashboard ──
export async function getDashboard() {
  const { data } = await api.get('/dashboard');
  return data;
}

export async function getSystemStats() {
  const { data } = await api.get('/dashboard/stats');
  return data;
}

export default api;
