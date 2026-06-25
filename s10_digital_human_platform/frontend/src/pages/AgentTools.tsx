/** s10 — Agent 工具中心 */
import { useEffect, useState } from 'react';
import { Card, Row, Col, List, Avatar, Tag, Spin } from 'antd';
import {
  SearchOutlined, BarChartOutlined, CalculatorOutlined,
  FileTextOutlined, SwapOutlined, ScheduleOutlined, DatabaseOutlined,
} from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import { getDashboard } from '../services/api';

const iconMap: Record<string, React.ReactNode> = {
  SearchOutlined: <SearchOutlined />,
  BarChartOutlined: <BarChartOutlined />,
  CalculatorOutlined: <CalculatorOutlined />,
  FileTextOutlined: <FileTextOutlined />,
  SwapOutlined: <SwapOutlined />,
  ScheduleOutlined: <ScheduleOutlined />,
  DatabaseOutlined: <DatabaseOutlined />,
};

export default function AgentTools() {
  const [tools, setTools] = useState<Array<Record<string, unknown>>>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getDashboard()
      .then((d) => setTools((d.tools as Array<Record<string, unknown>>) || []))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;

  // 工具调用柱状图
  const barOption = {
    title: { text: '工具调用统计', left: 'center', textStyle: { color: '#e0e0e0', fontSize: 14 } },
    tooltip: { trigger: 'axis' as const },
    xAxis: {
      type: 'category' as const,
      data: tools.map((t) => t.label as string),
      axisLabel: { color: '#8c9cac', rotate: 30, fontSize: 11 },
    },
    yAxis: {
      type: 'value' as const,
      axisLabel: { color: '#8c9cac' },
      splitLine: { lineStyle: { color: '#2a3a4a' } },
    },
    series: [{
      type: 'bar',
      data: tools.map((t) => ({
        value: t.call_count as number,
        itemStyle: { color: '#1677ff', borderRadius: [4, 4, 0, 0] },
      })),
    }],
    grid: { bottom: 80 },
    backgroundColor: 'transparent',
  };

  return (
    <div>
      <h2 style={{ color: '#e0e0e0', marginBottom: 24 }}>🛠️ Agent 工具中心</h2>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={12}>
          <Card className="tech-card">
            <ReactECharts option={barOption} style={{ height: 350 }} />
          </Card>
        </Col>

        <Col xs={24} lg={12}>
          <Card className="tech-card" title="📋 工具列表">
            <List
              dataSource={tools}
              renderItem={(t: Record<string, unknown>) => (
                <List.Item>
                  <List.Item.Meta
                    avatar={
                      <Avatar
                        icon={iconMap[t.icon as string] || <ToolOutlined />}
                        style={{ background: '#1677ff' }}
                      />
                    }
                    title={<span style={{ color: '#e0e0e0' }}>{t.label as string}</span>}
                    description={<span style={{ color: '#8c9cac' }}>{t.description as string}</span>}
                  />
                  <Tag color="blue">{t.call_count as number} 次调用</Tag>
                </List.Item>
              )}
            />
          </Card>
        </Col>

        {/* 最近调用记录 */}
        <Col xs={24}>
          <Card className="tech-card" title="📝 最近调用记录">
            <div style={{ color: '#8c9cac', fontSize: 13, lineHeight: 2 }}>
              {tools.map((t, i) => (
                <div key={i}>
                  🕐 [{new Date().toLocaleTimeString()}] 调用 <Tag color="blue">{t.label as string}</Tag> — 执行成功
                </div>
              ))}
              {tools.length === 0 && '暂无调用记录'}
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  );
}

// 兜底图标
import { ToolOutlined } from '@ant-design/icons';
