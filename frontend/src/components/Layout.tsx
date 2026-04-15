import { Layout as AntLayout, Menu } from 'antd';
import {
  CodeOutlined,
  LineChartOutlined,
  AppstoreOutlined,
  LogoutOutlined,
} from '@ant-design/icons';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';

const { Sider, Header, Content } = AntLayout;

export default function Layout() {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, logout } = useAuth();

  const menuItems = [
    { key: '/strategies', icon: <CodeOutlined />, label: '策略管理' },
    { key: '/templates', icon: <AppstoreOutlined />, label: '策略模板' },
  ];

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const selected = '/' + location.pathname.split('/')[1];

  return (
    <AntLayout className="app-layout">
      <Sider width={220} className="app-sider">
        <div className="logo">
          Quant<span>SaaS</span>
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[selected]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
          style={{ background: 'transparent', borderRight: 0, marginTop: 8 }}
        />
      </Sider>
      <AntLayout>
        <Header className="app-header">
          <span style={{ marginRight: 16, color: '#888' }}>
            {user?.username}
          </span>
          <LogoutOutlined
            style={{ fontSize: 18, color: '#888', cursor: 'pointer' }}
            onClick={handleLogout}
            aria-label="Logout"
            role="button"
            tabIndex={0}
          />
        </Header>
        <Content className="app-content">
          <Outlet />
        </Content>
      </AntLayout>
    </AntLayout>
  );
}
