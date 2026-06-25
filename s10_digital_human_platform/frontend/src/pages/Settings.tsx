/** s10 — 设置中心 */
import { useState, useEffect } from 'react';
import { Card, Row, Col, Select, Switch, Button, Radio, message, Descriptions } from 'antd';
import { ReloadOutlined } from '@ant-design/icons';
import { switchPersona, getPersonaList, switchLLMMode } from '../services/api';
import { useAppStore } from '../stores/appStore';

export default function Settings() {
  const app = useAppStore();
  const [personas, setPersonas] = useState<Array<{ name: string; emoji: string; style: string }>>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getPersonaList().then((d) => {
      setPersonas(d.personas || []);
      if (d.current) {
        app.setPersona(d.current.name, d.current.emoji);
      }
    });
  }, []);

  async function handlePersonaChange(name: string) {
    const result = await switchPersona(name);
    if (result.success && result.persona) {
      app.setPersona(result.persona.name, result.persona.emoji);
      message.success(`已切换至 ${result.persona.emoji} ${result.persona.name}`);
    }
  }

  async function handleLLMModeChange(mode: string) {
    setLoading(true);
    const result = await switchLLMMode(mode);
    setLoading(false);
    if (result.success) {
      app.setLLMMode(mode);
      message.success(`LLM 模式已切换至 ${mode}`);
    } else {
      message.error('切换失败');
    }
  }

  return (
    <div>
      <h2 style={{ color: '#e0e0e0', marginBottom: 24 }}>⚙️ 设置中心</h2>

      <Row gutter={[16, 16]}>
        {/* 人格设置 */}
        <Col xs={24} lg={12}>
          <Card className="tech-card" title="🎭 人格设置">
            <div style={{ marginBottom: 16 }}>
              <div style={{ color: '#8c9cac', marginBottom: 8 }}>当前人格</div>
              <div style={{ fontSize: 24, color: '#e0e0e0' }}>
                {app.currentPersonaEmoji} {app.currentPersona}
              </div>
            </div>
            <div style={{ marginBottom: 8, color: '#8c9cac' }}>切换人格</div>
            <Select
              value={app.currentPersona}
              onChange={handlePersonaChange}
              style={{ width: '100%' }}
              options={personas.map((p) => ({
                value: p.name,
                label: `${p.emoji} ${p.name} — ${p.style}`,
              }))}
            />
          </Card>
        </Col>

        {/* 模型设置 */}
        <Col xs={24} lg={12}>
          <Card className="tech-card" title="🤖 模型设置">
            <div style={{ marginBottom: 16 }}>
              <div style={{ color: '#8c9cac', marginBottom: 8 }}>LLM 模式</div>
              <Radio.Group
                value={app.llmMode}
                onChange={(e) => handleLLMModeChange(e.target.value)}
                buttonStyle="solid"
              >
                <Radio.Button value="mock">📦 Mock（离线模拟）</Radio.Button>
                <Radio.Button value="api">🤖 API（DeepSeek）</Radio.Button>
              </Radio.Group>
            </div>
            <div>
              <Descriptions column={1} size="small" labelStyle={{ color: '#8c9cac' }} contentStyle={{ color: '#e0e0e0' }}>
                <Descriptions.Item label="模型">deepseek-v4-pro</Descriptions.Item>
                <Descriptions.Item label="Max Tokens">1024</Descriptions.Item>
                <Descriptions.Item label="Base URL">https://api.deepseek.com/anthropic</Descriptions.Item>
              </Descriptions>
            </div>
          </Card>
        </Col>

        {/* 主动模式 */}
        <Col xs={24} lg={12}>
          <Card className="tech-card" title="💬 主动陪伴设置">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <div style={{ color: '#e0e0e0', fontWeight: 500 }}>主动陪伴模式</div>
                <div style={{ color: '#8c9cac', fontSize: 13 }}>
                  开启后机器人会在检测到负面情绪时主动关心你
                </div>
              </div>
              <Switch
                checked={app.proactiveMode}
                onChange={app.toggleProactive}
                checkedChildren="开"
                unCheckedChildren="关"
              />
            </div>
          </Card>
        </Col>

        {/* 关于 */}
        <Col xs={24} lg={12}>
          <Card className="tech-card" title="ℹ️ 关于系统">
            <Descriptions column={1} size="small" labelStyle={{ color: '#8c9cac' }} contentStyle={{ color: '#e0e0e0' }}>
              <Descriptions.Item label="项目">04EmotionBot</Descriptions.Item>
              <Descriptions.Item label="版本">s10 Digital Human Platform</Descriptions.Item>
              <Descriptions.Item label="前端">React 18 + TypeScript + Vite</Descriptions.Item>
              <Descriptions.Item label="后端">FastAPI + Python 3.11+</Descriptions.Item>
              <Descriptions.Item label="UI 框架">Ant Design 5 + TailwindCSS</Descriptions.Item>
              <Descriptions.Item label="图表引擎">ECharts 5</Descriptions.Item>
            </Descriptions>
            <Button
              icon={<ReloadOutlined />}
              onClick={() => window.location.reload()}
              style={{ marginTop: 16 }}
            >
              刷新页面
            </Button>
          </Card>
        </Col>
      </Row>
    </div>
  );
}
