/** s10 — 情绪分析中心（ECharts 图表） */
import { useEffect, useState } from 'react';
import { Card, Row, Col, Spin } from 'antd';
import ReactECharts from 'echarts-for-react';
import { getEmotionStats } from '../services/api';

const emotionColors: Record<string, string> = {
  happy: '#52c41a',
  sad: '#1677ff',
  angry: '#ff4d4f',
  anxious: '#faad14',
  neutral: '#8c9cac',
  excited: '#722ed1',
  lonely: '#13c2c2',
};

const emotionNames: Record<string, string> = {
  happy: '开心', sad: '难过', angry: '生气', anxious: '焦虑',
  neutral: '平静', excited: '兴奋', lonely: '孤独',
};

export default function EmotionAnalysis() {
  const [data, setData] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getEmotionStats()
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  if (!data) return <div>加载失败</div>;

  const dist = data.distribution as Record<string, number>;
  const trend = data.trend as Array<{ timestamp: string; emotion: string; trigger: string }>;
  const dominant = data.dominant as string;

  // 饼图配置
  const pieOption = {
    title: { text: '情绪占比分布', left: 'center', textStyle: { color: '#e0e0e0', fontSize: 14 } },
    tooltip: { trigger: 'item' as const },
    legend: { bottom: 0, textStyle: { color: '#8c9cac' } },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['50%', '50%'],
      data: Object.entries(dist).map(([k, v]) => ({
        name: emotionNames[k] || k,
        value: v,
        itemStyle: { color: emotionColors[k] || '#8c9cac' },
      })),
      label: { color: '#8c9cac' },
    }],
    backgroundColor: 'transparent',
  };

  // 趋势图配置
  const lineOption = {
    title: { text: '情绪趋势', left: 'center', textStyle: { color: '#e0e0e0', fontSize: 14 } },
    tooltip: { trigger: 'axis' as const },
    xAxis: {
      type: 'category' as const,
      data: trend.map((t) => t.timestamp.slice(5, 16)),
      axisLabel: { color: '#8c9cac', rotate: 45, fontSize: 10 },
    },
    yAxis: {
      type: 'value' as const,
      axisLabel: { color: '#8c9cac' },
      splitLine: { lineStyle: { color: '#2a3a4a' } },
    },
    series: [{
      data: trend.map((t, i) => ({ value: i + 1, itemStyle: { color: emotionColors[t.emotion] || '#1677ff' } })),
      type: 'line',
      smooth: true,
    }],
    grid: { bottom: 60 },
    backgroundColor: 'transparent',
  };

  // 柱状图
  const barOption = {
    title: { text: '各情绪统计', left: 'center', textStyle: { color: '#e0e0e0', fontSize: 14 } },
    tooltip: { trigger: 'axis' as const },
    xAxis: {
      type: 'category' as const,
      data: Object.keys(dist).map((k) => emotionNames[k] || k),
      axisLabel: { color: '#8c9cac' },
    },
    yAxis: {
      type: 'value' as const,
      axisLabel: { color: '#8c9cac' },
      splitLine: { lineStyle: { color: '#2a3a4a' } },
    },
    series: [{
      type: 'bar',
      data: Object.entries(dist).map(([k, v]) => ({
        value: v,
        itemStyle: { color: emotionColors[k] || '#8c9cac', borderRadius: [4, 4, 0, 0] },
      })),
    }],
    backgroundColor: 'transparent',
  };

  return (
    <div>
      <h2 style={{ color: '#e0e0e0', marginBottom: 24 }}>
        😊 情绪分析中心 — 主导情绪：{emotionNames[dominant] || dominant}
      </h2>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={12}>
          <Card className="tech-card">
            <ReactECharts option={pieOption} style={{ height: 350 }} />
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card className="tech-card">
            <ReactECharts option={barOption} style={{ height: 350 }} />
          </Card>
        </Col>
        <Col xs={24}>
          <Card className="tech-card">
            <ReactECharts option={lineOption} style={{ height: 350 }} />
          </Card>
        </Col>
      </Row>
    </div>
  );
}
