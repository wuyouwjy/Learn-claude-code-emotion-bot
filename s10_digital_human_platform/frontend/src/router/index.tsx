/** s10 — 路由配置 */
import { Routes, Route, Navigate } from 'react-router-dom';
import MainLayout from '../layouts/MainLayout';
import Dashboard from '../pages/Dashboard';
import Chat from '../pages/Chat';
import MemoryCenter from '../pages/MemoryCenter';
import EmotionAnalysis from '../pages/EmotionAnalysis';
import PlannerCenter from '../pages/PlannerCenter';
import AgentTools from '../pages/AgentTools';
import SystemMonitor from '../pages/SystemMonitor';
import Settings from '../pages/Settings';

export default function AppRouter() {
  return (
    <Routes>
      <Route path="/" element={<MainLayout />}>
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="dashboard" element={<Dashboard />} />
        <Route path="chat" element={<Chat />} />
        <Route path="memory" element={<MemoryCenter />} />
        <Route path="emotion" element={<EmotionAnalysis />} />
        <Route path="planner" element={<PlannerCenter />} />
        <Route path="tools" element={<AgentTools />} />
        <Route path="monitor" element={<SystemMonitor />} />
        <Route path="settings" element={<Settings />} />
      </Route>
    </Routes>
  );
}
