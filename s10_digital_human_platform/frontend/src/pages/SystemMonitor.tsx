/** s10 — 系统监控中心 */
import { useEffect, useState } from 'react';
import { Card, Row, Col, Statistic, Spin } from 'antd';
import {
  ApiOutlined, DatabaseOutlined, SmileOutlined,
  PartitionOutlined, MessageOutlined, ClockCircleOutlined,
} from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import { getSystemStats } from '../services/api';

export default function SystemMonitor() {
  const [data, setData] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getSystemStats()
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  if (!data) return <div>加载失败</div>;

  const uptimeMin = Math.round((data.uptime_seconds as number) / 60);

  // 系统负载雷达图
  const gaugeOption = {
    title: { text: '系统负载概览', left: 'center', textStyle: { color: '#e0e0e0', fontSize: 14 } },
    radar: {
      indicator: [
        { name: 'API 调用', max: 100 },
        { name: '记忆条目', max: 100 },
        { name: '情绪记录', max: 100 },
        { name: '规划任务', max: 50 },
        { name: '聊天总数', max: 100 },
      ],
      axisName: { color: '#8c9cac' },
      splitArea: { areaStyle: { color: ['#1e2d3d', '#1a2838'] } },
    },
    series: [{
      type: 'radar',
      data: [{
        value: [
          data.api_calls || 0,
          Math.min(data.memory_count as number, 100),
          Math.min(data.emotion_records as number, 100),
          Math.min(data.plan_count as number, 50),
          Math.min(data.chat_count as number, 100),
        ],
        areaStyle: { color: 'rgba(22, 119, 255, 0.3)' },
        lineStyle: { color: '#1677ff' },
        itemStyle: { color: '#1677ff' },
      }],
    }],
    backgroundColor: 'transparent',
  };

  return (
    <div>
      <h2 style={{ color: '#e0e0e0', marginBottom: 24 }}>📡 系统监控中心</h2>

      <Row gutter={[16, 16]}>
        <Col xs={12} sm={8} lg={4}>
          <Card className="tech-card">
            <Statistic
              title="API 调用"
              value={data.api_calls as number}
              prefix={<ApiOutlined />}
              valueStyle={{ color: '#1677ff' }}
            />
          </Card>
        </Col>
        <Col xs={12} sm={8} lg={4}>
          <Card className="tech-card">
            <Statistic
              title="记忆条目"
              value={data.memory_count as number}
              prefix={<DatabaseOutlined />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col xs={12} sm={8} lg={4}>
          <Card className="tech-card">
            <Statistic
              title="情绪记录"
              value={data.emotion_records as number}
              prefix={<SmileOutlined />}
              valueStyle={{ color: '#faad14' }}
            />
          </Card>
        </Col>
        <Col xs={12} sm={8} lg={4}>
          <Card className="tech-card">
            <Statistic
              title="规划任务"
              value={data.plan_count as number}
              prefix={<PartitionOutlined />}
              valueStyle={{ color: '#722ed1' }}
            />
          </Card>
        </Col>
        <Col xs={12} sm={8} lg={4}>
          <Card className="tech-card">
            <Statistic
              title="聊天总数"
              value={data.chat_count as number}
              prefix={<MessageOutlined />}
              valueStyle={{ color: '#13c2c2' }}
            />
          </Card>
        </Col>
        <Col xs={12} sm={8} lg={4}>
          <Card className="tech-card">
            <Statistic
              title="运行时长"
              value={`${uptimeMin} 分钟`}
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: '#ff7a45' }}
            />
          </Card>
        </Col>

        <Col xs={24} lg={12}>
          <Card className="tech-card">
            <ReactECharts option={gaugeOption} style={{ height: 350 }} />
          </Card>
        </Col>

        {/* 系统信息 */}
        <Col xs={24} lg={12}>
          <Card className="tech-card" title="🖥️ 系统信息">
            <div style={{ color: '#8c9cac', fontSize: 14, lineHeight: 2.5 }}>
              <div>📦 项目：04EmotionBot</div>
              <div>🏷️ 版本：s10 Digital Human Platform</div>
              <div>🐍 后端：FastAPI + Python 3.11+</div>
              <div>⚛️ 前端：React 18 + TypeScript + Vite</div>
              <div>🎨 UI：Ant Design 5 + TailwindCSS</div>
              <div>📊 图表：ECharts 5</div>
              <div>🔧 状态管理：Zustand</div>
              <div>🌐 HTTP：Axios</div>
              <div>🕐 启动时间：{new Date(Date.now() - (data.uptime_seconds as number) * 1000).toLocaleString()}</div>
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  );
}
