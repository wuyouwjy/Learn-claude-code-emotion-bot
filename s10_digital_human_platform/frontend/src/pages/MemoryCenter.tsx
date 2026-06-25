/** s10 — 记忆中心 */
import { useEffect, useState } from 'react';
import { Card, Row, Col, Descriptions, Tag, List, Input, Button, message, Empty, Spin } from 'antd';
import { SearchOutlined, DeleteOutlined, ReloadOutlined } from '@ant-design/icons';
import { getMemorySummary, searchMemory, clearMemory } from '../services/api';

export default function MemoryCenter() {
  const [data, setData] = useState<Record<string, unknown> | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResult, setSearchResult] = useState<string>('');
  const [loading, setLoading] = useState(true);

  async function load() {
    setLoading(true);
    try {
      const d = await getMemorySummary();
      setData(d);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function handleSearch() {
    if (!searchQuery.trim()) return;
    const r = await searchMemory(searchQuery);
    setSearchResult(r.relevant);
  }

  async function handleClear() {
    await clearMemory();
    message.success('记忆已清空');
    load();
  }

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  if (!data) return <div>加载失败</div>;

  const profile = data.user_profile as Record<string, unknown>;
  const eh = data.emotion_history_count as number;
  const ie = data.important_events_count as number;
  const ph = data.plan_history_count as number;
  const st = data.short_term_count as number;

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <h2 style={{ color: '#e0e0e0', margin: 0 }}>🧠 记忆中心</h2>
        <div style={{ display: 'flex', gap: 8 }}>
          <Button icon={<ReloadOutlined />} onClick={load}>刷新</Button>
          <Button icon={<DeleteOutlined />} danger onClick={handleClear}>清空记忆</Button>
        </div>
      </div>

      <Row gutter={[16, 16]}>
        {/* 用户画像 */}
        <Col xs={24} lg={8}>
          <Card className="tech-card" title="👤 用户画像">
            <Descriptions column={1} size="small" labelStyle={{ color: '#8c9cac' }} contentStyle={{ color: '#e0e0e0' }}>
              <Descriptions.Item label="称呼">{profile.name ? (profile.name as string) : '（未知）'}</Descriptions.Item>
              <Descriptions.Item label="偏好">
                {(profile.preferences as string[])?.length > 0
                  ? (profile.preferences as string[]).map((p, i) => <Tag key={i} color="blue">{p}</Tag>)
                  : '（暂无）'}
              </Descriptions.Item>
              <Descriptions.Item label="话题">
                {(profile.topics as string[])?.length > 0
                  ? (profile.topics as string[]).map((t, i) => <Tag key={i} color="green">{t}</Tag>)
                  : '（暂无）'}
              </Descriptions.Item>
            </Descriptions>
          </Card>
        </Col>

        {/* 记忆统计 */}
        <Col xs={24} lg={8}>
          <Card className="tech-card" title="📊 记忆统计">
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
              <div className="tech-card" style={{ padding: 16, textAlign: 'center' }}>
                <div className="stat-value">{eh}</div>
                <div style={{ color: '#8c9cac', marginTop: 4 }}>情绪记录</div>
              </div>
              <div className="tech-card" style={{ padding: 16, textAlign: 'center' }}>
                <div className="stat-value">{ie}</div>
                <div style={{ color: '#8c9cac', marginTop: 4 }}>重要事件</div>
              </div>
              <div className="tech-card" style={{ padding: 16, textAlign: 'center' }}>
                <div className="stat-value">{ph}</div>
                <div style={{ color: '#8c9cac', marginTop: 4 }}>规划历史</div>
              </div>
              <div className="tech-card" style={{ padding: 16, textAlign: 'center' }}>
                <div className="stat-value">{st}</div>
                <div style={{ color: '#8c9cac', marginTop: 4 }}>短期对话</div>
              </div>
            </div>
          </Card>
        </Col>

        {/* 记忆搜索 */}
        <Col xs={24} lg={8}>
          <Card className="tech-card" title="🔍 记忆搜索">
            <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
              <Input
                placeholder="搜索记忆关键词..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onPressEnter={handleSearch}
              />
              <Button icon={<SearchOutlined />} onClick={handleSearch} type="primary">搜索</Button>
            </div>
            {searchResult ? (
              <div style={{
                background: '#1a2838',
                borderRadius: 6,
                padding: 12,
                color: '#e0e0e0',
                whiteSpace: 'pre-wrap',
                maxHeight: 300,
                overflow: 'auto',
                fontSize: 13,
              }}>
                {searchResult}
              </div>
            ) : (
              <Empty description="输入关键词搜索记忆" image={Empty.PRESENTED_IMAGE_SIMPLE} />
            )}
          </Card>
        </Col>
      </Row>
    </div>
  );
}
