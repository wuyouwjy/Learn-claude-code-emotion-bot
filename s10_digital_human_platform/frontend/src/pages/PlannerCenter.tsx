/** s10 — Planner 中心 */
import { useEffect, useState } from 'react';
import { Card, Row, Col, Steps, Tag, Progress, Spin, Empty, Timeline } from 'antd';
import { CheckCircleOutlined, CloseCircleOutlined, ClockCircleOutlined } from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import { getPlannerStatus } from '../services/api';

export default function PlannerCenter() {
  const [data, setData] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getPlannerStatus()
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  if (!data) return <div>加载失败</div>;

  const plan = data.current_plan as Record<string, unknown> | null;
  const steps = (plan?.steps as Array<Record<string, unknown>>) || [];
  const completed = steps.filter((s) => s.status === 'completed').length;
  const percent = steps.length > 0 ? Math.round((completed / steps.length) * 100) : 0;

  // DAG 图（用 Sankey 模拟工作流）
  const dagOption = {
    title: { text: 'Workflow DAG', left: 'center', textStyle: { color: '#e0e0e0', fontSize: 14 } },
    series: [{
      type: 'graph',
      layout: 'force',
      roam: true,
      data: steps.map((s, i) => ({
        name: `步骤${s.step}`,
        category: s.status,
        symbolSize: 40,
        label: { show: true, color: '#e0e0e0', fontSize: 11 },
      })),
      links: steps.slice(1).map((s, i) => ({
        source: `步骤${steps[i].step}`,
        target: `步骤${s.step}`,
      })),
      categories: [
        { name: 'completed', itemStyle: { color: '#52c41a' } },
        { name: 'pending', itemStyle: { color: '#8c9cac' } },
        { name: 'failed', itemStyle: { color: '#ff4d4f' } },
        { name: 'running', itemStyle: { color: '#1677ff' } },
      ],
      force: { repulsion: 200, edgeLength: [100, 200] },
    }],
    backgroundColor: 'transparent',
  };

  return (
    <div>
      <h2 style={{ color: '#e0e0e0', marginBottom: 24 }}>📋 Planner 中心</h2>

      <Row gutter={[16, 16]}>
        {/* 状态卡片 */}
        <Col xs={12} sm={6}>
          <Card className="tech-card">
            <div style={{ textAlign: 'center' }}>
              <div className="stat-value">{data.active_tasks as number}</div>
              <div style={{ color: '#8c9cac' }}>活跃任务</div>
            </div>
          </Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card className="tech-card">
            <div style={{ textAlign: 'center' }}>
              <div className="stat-value" style={{ WebkitTextFillColor: '#52c41a' }}>{data.completed_tasks as number}</div>
              <div style={{ color: '#8c9cac' }}>已完成</div>
            </div>
          </Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card className="tech-card">
            <div style={{ textAlign: 'center' }}>
              <div className="stat-value" style={{ WebkitTextFillColor: '#ff4d4f' }}>{data.failed_tasks as number}</div>
              <div style={{ color: '#8c9cac' }}>失败</div>
            </div>
          </Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card className="tech-card">
            <div style={{ textAlign: 'center' }}>
              <div className="stat-value" style={{ WebkitTextFillColor: '#722ed1' }}>{data.history_count as number}</div>
              <div style={{ color: '#8c9cac' }}>历史</div>
            </div>
          </Card>
        </Col>

        {/* 当前任务 */}
        <Col xs={24} lg={12}>
          <Card className="tech-card" title="📌 当前任务">
            {plan ? (
              <div>
                <div style={{ color: '#e0e0e0', marginBottom: 16 }}>
                  🎯 {(plan.task as string) || '未知任务'}
                </div>
                <Progress percent={percent} status={percent === 100 ? 'success' : 'active'} />
                <div style={{ color: '#8c9cac', marginTop: 8 }}>
                  版本 v{plan.version as number} · {data.current_task_progress as string}
                </div>
                <div style={{ marginTop: 16 }}>
                  <Steps
                    direction="vertical"
                    size="small"
                    current={completed}
                    items={steps.map((s) => ({
                      title: <span style={{ color: '#e0e0e0', fontSize: 13 }}>{s.description as string}</span>,
                      status: s.status === 'completed' ? 'finish' : s.status === 'failed' ? 'error' : 'wait',
                      icon: s.status === 'completed' ? <CheckCircleOutlined /> : s.status === 'failed' ? <CloseCircleOutlined /> : <ClockCircleOutlined />,
                    }))}
                  />
                </div>
              </div>
            ) : (
              <Empty description="暂无活跃任务" image={Empty.PRESENTED_IMAGE_SIMPLE} />
            )}
          </Card>
        </Col>

        {/* DAG 图 */}
        <Col xs={24} lg={12}>
          <Card className="tech-card">
            {steps.length > 0 ? (
              <ReactECharts option={dagOption} style={{ height: 350 }} />
            ) : (
              <Empty description="暂无工作流数据" image={Empty.PRESENTED_IMAGE_SIMPLE} />
            )}
          </Card>
        </Col>
      </Row>
    </div>
  );
}
