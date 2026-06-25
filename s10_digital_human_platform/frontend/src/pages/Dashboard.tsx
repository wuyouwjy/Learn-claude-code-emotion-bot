/** s10 — Dashboard 首页 */
import { useEffect, useState } from 'react';
import { Row, Col, Card, Statistic, Tag, Spin, List, Avatar } from 'antd';
import {
  RobotOutlined,
  SmileOutlined,
  DatabaseOutlined,
  ToolOutlined,
  PartitionOutlined,
  EyeOutlined,
  ThunderboltOutlined,
  CheckCircleOutlined,
} from '@ant-design/icons';
import { getDashboard } from '../services/api';

const capabilityIcons: Record<string, React.ReactNode> = {
  emotion: <SmileOutlined />,
  persona: <RobotOutlined />,
  memory: <DatabaseOutlined />,
  agent: <ToolOutlined />,
  planner: <PartitionOutlined />,
  multimodal: <EyeOutlined />,
};

const capabilityLabels: Record<string, string> = {
  emotion: '情绪识别',
  persona: '人格系统',
  memory: '长期记忆',
  agent: 'Agent 工具',
  planner: '任务规划',
  multimodal: '多模态',
};

export default function Dashboard() {
  const [data, setData] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getDashboard()
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  if (!data) return <div>加载失败</div>;

  const caps = data.capabilities as Record<string, boolean>;
  const tools = data.tools as Array<Record<string, unknown>>;

  return (
    <div>
      <h2 style={{ color: '#e0e0e0', marginBottom: 24 }}>📊 系统 Dashboard</h2>

      {/* 系统状态卡片 */}
      <Row gutter={[16, 16]}>
        <Col xs={12} sm={8} lg={4}>
          <Card className="tech-card" hoverable>
            <Statistic
              title="当前人格"
              value={`${data.current_persona_emoji} ${data.current_persona}`}
              valueStyle={{ color: '#1677ff', fontSize: 18 }}
            />
          </Card>
        </Col>
        <Col xs={12} sm={8} lg={4}>
          <Card className="tech-card" hoverable>
            <Statistic
              title="当前情绪"
              value={data.current_emotion as string}
              valueStyle={{ color: '#52c41a', fontSize: 18 }}
              prefix={<SmileOutlined />}
            />
          </Card>
        </Col>
        <Col xs={12} sm={8} lg={4}>
          <Card className="tech-card" hoverable>
            <Statistic
              title="记忆数量"
              value={data.memory_count as number}
              valueStyle={{ color: '#faad14', fontSize: 18 }}
              prefix={<DatabaseOutlined />}
            />
          </Card>
        </Col>
        <Col xs={12} sm={8} lg={4}>
          <Card className="tech-card" hoverable>
            <Statistic
              title="总对话"
              value={data.total_chats as number}
              valueStyle={{ color: '#722ed1', fontSize: 18 }}
              prefix={<ThunderboltOutlined />}
            />
          </Card>
        </Col>
        <Col xs={12} sm={8} lg={4}>
          <Card className="tech-card" hoverable>
            <Statistic
              title="总规划"
              value={data.total_plans as number}
              valueStyle={{ color: '#13c2c2', fontSize: 18 }}
              prefix={<PartitionOutlined />}
            />
          </Card>
        </Col>
        <Col xs={12} sm={8} lg={4}>
          <Card className="tech-card" hoverable>
            <Statistic
              title="LLM 模式"
              value={data.llm_mode as string}
              valueStyle={{ color: '#ff7a45', fontSize: 18 }}
              prefix={<RobotOutlined />}
            />
          </Card>
        </Col>
      </Row>

      {/* 能力卡片 */}
      <h3 style={{ color: '#e0e0e0', margin: '24px 0 16px' }}>⚡ 系统能力</h3>
      <Row gutter={[16, 16]}>
        {Object.entries(caps).map(([key, enabled]) => (
          <Col xs={12} sm={8} lg={4} key={key}>
            <Card className="tech-card" hoverable>
              <div style={{ textAlign: 'center' }}>
                <div style={{ fontSize: 32, marginBottom: 8 }}>
                  {capabilityIcons[key] || <CheckCircleOutlined />}
                </div>
                <div style={{ color: '#8c9cac', marginBottom: 8 }}>
                  {capabilityLabels[key] || key}
                </div>
                <Tag color={enabled ? 'green' : 'red'}>{enabled ? '✅ 已启用' : '❌ 未启用'}</Tag>
              </div>
            </Card>
          </Col>
        ))}
      </Row>

      {/* 工具统计 */}
      <h3 style={{ color: '#e0e0e0', margin: '24px 0 16px' }}>🛠️ 工具使用统计</h3>
      <Card className="tech-card">
        <List
          dataSource={tools}
          renderItem={(t: Record<string, unknown>) => (
            <List.Item>
              <List.Item.Meta
                avatar={<Avatar icon={<ToolOutlined />} style={{ background: '#1677ff' }} />}
                title={<span style={{ color: '#e0e0e0' }}>{t.label as string}</span>}
                description={t.description as string}
              />
              <Tag color="blue">调用 {t.call_count as number} 次</Tag>
            </List.Item>
          )}
        />
      </Card>
    </div>
  );
}
