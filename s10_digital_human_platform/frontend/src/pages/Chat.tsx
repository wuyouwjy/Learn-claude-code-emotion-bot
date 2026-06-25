/** s10 — 聊天界面（ChatGPT 风格） */
import { useState, useRef, useEffect } from 'react';
import { Input, Button, Card, Tag, Space, Select, Badge, Divider } from 'antd';
import { SendOutlined, ClearOutlined, RobotOutlined, UserOutlined } from '@ant-design/icons';
import { sendMessage, sendPlan } from '../services/api';
import { useChatStore } from '../stores/chatStore';
import { useAppStore } from '../stores/appStore';

export default function Chat() {
  const { messages, loading, addMessage, setLoading, clearMessages } = useChatStore();
  const { currentPersona, currentPersonaEmoji, currentEmotion } = useAppStore();
  const [input, setInput] = useState('');
  const [mode, setMode] = useState<'chat' | 'plan'>('chat');
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  async function handleSend() {
    const text = input.trim();
    if (!text || loading) return;

    addMessage({ role: 'user', content: text });
    setInput('');
    setLoading(true);

    try {
      if (mode === 'plan') {
        const result = await sendPlan(text, true);
        addMessage({
          role: 'assistant',
          content: result.summary,
          plan: result.plan,
        });
      } else {
        const result = await sendMessage(text, 'chat');
        addMessage({
          role: 'assistant',
          content: result.text_response,
          emotion: result.emotion,
        });
      }
    } catch {
      addMessage({ role: 'assistant', content: '[错误] 请求失败，请检查后端是否启动。' });
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ display: 'flex', height: 'calc(100vh - 120px)', gap: 16 }}>
      {/* 主聊天区 */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        <Card
          className="tech-card"
          style={{ flex: 1, marginBottom: 12, overflow: 'auto' }}
          bodyStyle={{ padding: 16 }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
            <Select
              value={mode}
              onChange={(v) => setMode(v)}
              style={{ width: 120 }}
              options={[
                { value: 'chat', label: '💬 聊天' },
                { value: 'plan', label: '📋 规划' },
              ]}
            />
            <Button icon={<ClearOutlined />} onClick={clearMessages}>
              清空
            </Button>
          </div>
          <Divider style={{ margin: '0 0 12px', borderColor: '#2a3a4a' }} />

          {messages.map((msg) => (
            <div
              key={msg.id}
              style={{
                marginBottom: 16,
                display: 'flex',
                gap: 12,
                justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
              }}
            >
              {msg.role === 'assistant' && (
                <RobotOutlined style={{ fontSize: 20, color: '#1677ff', marginTop: 4 }} />
              )}
              <div
                style={{
                  maxWidth: '70%',
                  padding: '10px 14px',
                  borderRadius: 8,
                  background: msg.role === 'user' ? '#1677ff' : '#1e2d3d',
                  color: '#e0e0e0',
                  whiteSpace: 'pre-wrap',
                  wordBreak: 'break-word',
                  border: msg.role === 'assistant' ? '1px solid #2a3a4a' : 'none',
                }}
              >
                {msg.content}
                {msg.plan && (
                  <div style={{ marginTop: 8 }}>
                    <Tag color="purple">📋 已生成计划 v{msg.plan.version as number}</Tag>
                  </div>
                )}
              </div>
              {msg.role === 'user' && (
                <UserOutlined style={{ fontSize: 20, color: '#52c41a', marginTop: 4 }} />
              )}
            </div>
          ))}
          {loading && (
            <div style={{ color: '#8c9cac', textAlign: 'center' }}>
              <RobotOutlined spin /> 正在思考...
            </div>
          )}
          <div ref={bottomRef} />
        </Card>

        {/* 输入框 */}
        <Space.Compact style={{ width: '100%' }}>
          <Input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onPressEnter={handleSend}
            placeholder={mode === 'plan' ? '输入任务描述（如：帮我制定机器学习的学习计划）' : '输入消息...'}
            disabled={loading}
            size="large"
          />
          <Button
            type="primary"
            icon={<SendOutlined />}
            onClick={handleSend}
            loading={loading}
            size="large"
          >
            发送
          </Button>
        </Space.Compact>
      </div>

      {/* 右侧信息栏 */}
      <div style={{ width: 240, display: 'flex', flexDirection: 'column', gap: 12 }}>
        <Card className="tech-card" title="当前状态" size="small">
          <div style={{ marginBottom: 8 }}>
            <Badge status="processing" text={<span style={{ color: '#8c9cac' }}>人格</span>} />
            <div style={{ fontSize: 16, marginTop: 4 }}>
              {currentPersonaEmoji} {currentPersona}
            </div>
          </div>
          <div style={{ marginBottom: 8 }}>
            <Badge status="success" text={<span style={{ color: '#8c9cac' }}>情绪</span>} />
            <div style={{ fontSize: 16, marginTop: 4 }}>{currentEmotion || 'neutral'}</div>
          </div>
          <div>
            <Badge status="default" text={<span style={{ color: '#8c9cac' }}>模式</span>} />
            <div style={{ marginTop: 4 }}>
              <Tag color={mode === 'plan' ? 'purple' : 'blue'}>
                {mode === 'plan' ? '📋 规划模式' : '💬 聊天模式'}
              </Tag>
            </div>
          </div>
        </Card>

        <Card className="tech-card" title="快捷命令" size="small">
          <div style={{ color: '#8c9cac', fontSize: 13, lineHeight: 2 }}>
            💬 聊天模式 → 直接对话<br />
            📋 规划模式 → 任务拆解<br />
            🎯 试试：帮我制定健身计划<br />
            🎯 试试：总结AI发展趋势
          </div>
        </Card>
      </div>
    </div>
  );
}
