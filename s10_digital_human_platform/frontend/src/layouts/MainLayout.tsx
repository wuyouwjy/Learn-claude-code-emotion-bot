/** s10 — 主布局（左侧菜单 + 顶部导航 + 内容区） */
import { useState } from 'react';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import { Layout, Menu, Typography } from 'antd';
import {
  DashboardOutlined,
  MessageOutlined,
  DatabaseOutlined,
  SmileOutlined,
  PartitionOutlined,
  ToolOutlined,
  MonitorOutlined,
  SettingOutlined,
  RobotOutlined,
} from '@ant-design/icons';

const { Header, Sider, Content } = Layout;
const { Text } = Typography;

const menuItems = [
  { key: '/dashboard', icon: <DashboardOutlined />, label: 'Dashboard' },
  { key: '/chat', icon: <MessageOutlined />, label: '聊天界面' },
  { key: '/memory', icon: <DatabaseOutlined />, label: '记忆中心' },
  { key: '/emotion', icon: <SmileOutlined />, label: '情绪分析' },
  { key: '/planner', icon: <PartitionOutlined />, label: 'Planner 中心' },
  { key: '/tools', icon: <ToolOutlined />, label: 'Agent 工具' },
  { key: '/monitor', icon: <MonitorOutlined />, label: '系统监控' },
  { key: '/settings', icon: <SettingOutlined />, label: '设置' },
];

export default function MainLayout() {
  const [collapsed, setCollapsed] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  return (
    <Layout style={{ minHeight: '100vh' }}>
      {/* 左侧菜单 */}
      <Sider
        collapsible
        collapsed={collapsed}
        onCollapse={setCollapsed}
        style={{ background: '#0d1b2a', borderRight: '1px solid #2a3a4a' }}
        theme="dark"
      >
        <div
          style={{
            height: 64,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            borderBottom: '1px solid #2a3a4a',
          }}
        >
          <RobotOutlined style={{ fontSize: collapsed ? 20 : 24, color: '#1677ff' }} />
          {!collapsed && (
            <Text strong style={{ color: '#1677ff', marginLeft: 8, fontSize: 16 }}>
              04EmotionBot
            </Text>
          )}
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
          style={{ background: 'transparent', borderRight: 'none', marginTop: 8 }}
        />
      </Sider>

      <Layout>
        {/* 顶部导航 */}
        <Header
          style={{
            background: '#1e2d3d',
            borderBottom: '1px solid #2a3a4a',
            display: 'flex',
            alignItems: 'center',
            padding: '0 24px',
            height: 48,
          }}
        >
          <Text style={{ color: '#8c9cac', fontSize: 14 }}>
            s10 Digital Human Platform — 可视化数字人平台
          </Text>
        </Header>

        {/* 内容区 */}
        <Content style={{ margin: 16, overflow: 'auto' }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
}
