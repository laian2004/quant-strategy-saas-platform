import { useEffect, useState } from 'react';
import { Button, Table, Space, Modal, Form, Input, message, Tag } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined, PlayCircleOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import type { Strategy } from '../types';

export default function Strategies() {
  const [strategies, setStrategies] = useState<Strategy[]>([]);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [form] = Form.useForm();
  const navigate = useNavigate();

  const fetchStrategies = async () => {
    setLoading(true);
    try {
      const { data } = await api.get<Strategy[]>('/strategies/');
      setStrategies(data);
    } catch {
      message.error('获取策略列表失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchStrategies(); }, []);

  const handleCreate = async (values: { name: string; description: string }) => {
    try {
      await api.post('/strategies/', {
        ...values,
        code: 'def strategy(prices, capital):\n    equity_curve = [capital] * len(prices)\n    return equity_curve\n',
      });
      message.success('策略创建成功');
      setModalOpen(false);
      form.resetFields();
      fetchStrategies();
    } catch {
      message.error('创建失败');
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await api.delete(`/strategies/${id}`);
      message.success('已删除');
      fetchStrategies();
    } catch {
      message.error('删除失败');
    }
  };

  const columns = [
    { title: '策略名称', dataIndex: 'name', key: 'name' },
    { title: '描述', dataIndex: 'description', key: 'description', ellipsis: true },
    {
      title: '创建时间', dataIndex: 'created_at', key: 'created_at',
      render: (v: string) => v ? new Date(v).toLocaleDateString() : '-',
    },
    {
      title: '状态', key: 'status',
      render: () => <Tag color="green">就绪</Tag>,
    },
    {
      title: '操作', key: 'actions',
      render: (_: unknown, record: Strategy) => (
        <Space>
          <Button size="small" icon={<EditOutlined />} onClick={() => navigate(`/editor/${record.id}`)}>
            编辑
          </Button>
          <Button size="small" type="primary" icon={<PlayCircleOutlined />} onClick={() => navigate(`/backtest/${record.id}`)}>
            回测
          </Button>
          <Button size="small" danger icon={<DeleteOutlined />} onClick={() => handleDelete(record.id)}>
            删除
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <div className="page-header">
        <h2>策略管理</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>
          新建策略
        </Button>
      </div>
      <Table
        dataSource={strategies}
        columns={columns}
        rowKey="id"
        loading={loading}
        pagination={{ pageSize: 10 }}
      />
      <Modal
        title="新建策略"
        open={modalOpen}
        onCancel={() => setModalOpen(false)}
        onOk={() => form.submit()}
      >
        <Form form={form} layout="vertical" onFinish={handleCreate}>
          <Form.Item name="name" label="策略名称" rules={[{ required: true }]}>
            <Input placeholder="输入策略名称" />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} placeholder="策略描述" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
