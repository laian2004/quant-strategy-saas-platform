import { useEffect, useRef, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Alert, Button, Card, DatePicker, Form, Input, InputNumber, Space, Table, Tag, Typography, message } from 'antd';
import type { ColumnsType } from 'antd/es/table';
import { ClockCircleOutlined, PlayCircleOutlined } from '@ant-design/icons';
import type { AxiosError } from 'axios';
import api from '../services/api';
import type { BacktestResult } from '../types';

const STATUS_COLORS: Record<string, string> = {
  pending: 'gold',
  running: 'blue',
  completed: 'green',
  failed: 'red',
};

const STATUS_LABELS: Record<string, string> = {
  pending: '排队中',
  running: '运行中',
  completed: '已完成',
  failed: '失败',
};

export default function Backtest() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState<BacktestResult[]>([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [taskStatus, setTaskStatus] = useState<string>('pending');
  const pollRef = useRef<number | null>(null);

  useEffect(() => {
    fetchHistory();
    return () => {
      if (pollRef.current) {
        window.clearInterval(pollRef.current);
      }
    };
  }, []);

  const fetchHistory = async () => {
    setHistoryLoading(true);
    try {
      const { data } = await api.get<BacktestResult[]>('/backtest/history');
      setHistory(data.slice(0, 6));
    } catch {
      message.error('加载最近回测失败');
    } finally {
      setHistoryLoading(false);
    }
  };

  const startPolling = (backtestId: number) => {
    if (pollRef.current) {
      window.clearInterval(pollRef.current);
    }

    pollRef.current = window.setInterval(async () => {
      try {
        const { data } = await api.get<BacktestResult>(`/backtest/status/${backtestId}`);
        setTaskStatus(data.status);

        if (data.status === 'completed' || data.status === 'failed') {
          if (pollRef.current) {
            window.clearInterval(pollRef.current);
            pollRef.current = null;
          }
          setLoading(false);
          await fetchHistory();
          if (data.status === 'completed') {
            message.success('回测完成，正在打开报告');
          } else {
            message.warning(data.error_message || '回测失败，正在打开报告');
          }
          navigate(`/report/${backtestId}`);
        }
      } catch {
        if (pollRef.current) {
          window.clearInterval(pollRef.current);
          pollRef.current = null;
        }
        setLoading(false);
        message.error('轮询回测状态失败');
      }
    }, 1500);
  };

  const getErrorMessage = (error: unknown) => {
    const axiosError = error as AxiosError<{ detail?: string }>;
    return axiosError.response?.data?.detail || '提交回测失败';
  };

  const handleSubmit = async (values: {
    symbol: string;
    start_date: any;
    end_date: any;
    initial_capital: number;
  }) => {
    setLoading(true);
    setTaskStatus('pending');
    try {
      const params = {
        symbol: values.symbol.trim().toUpperCase(),
        start_date: values.start_date.format('YYYY-MM-DD'),
        end_date: values.end_date.format('YYYY-MM-DD'),
        initial_capital: values.initial_capital,
      };
      const { data } = await api.post<BacktestResult>('/backtest/submit', {
        strategy_id: Number(id),
        params,
      });
      message.success(`回测已提交：${params.symbol}`);
      await fetchHistory();
      startPolling(data.id);
    } catch (error) {
      message.error(getErrorMessage(error));
      setLoading(false);
    }
  };

  const historyColumns: ColumnsType<BacktestResult> = [
    {
      title: '标的',
      key: 'symbol',
      render: (_, record) => record.result?.meta.symbol || record.params?.symbol || '-',
    },
    {
      title: '区间',
      key: 'range',
      render: (_, record) => {
        const start = record.result?.meta.data_start || record.params?.start_date;
        const end = record.result?.meta.data_end || record.params?.end_date;
        return start && end ? `${start} ~ ${end}` : '-';
      },
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => (
        <Tag color={STATUS_COLORS[status] || 'default'}>
          {STATUS_LABELS[status] || status}
        </Tag>
      ),
    },
    {
      title: '提交时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (value?: string) => (value ? new Date(value).toLocaleString() : '-'),
    },
    {
      title: '操作',
      key: 'actions',
      render: (_, record) => (
        <Button size="small" onClick={() => navigate(`/report/${record.id}`)}>
          查看报告
        </Button>
      ),
    },
  ];

  return (
    <div>
      <div className="page-header">
        <h2>回测配置</h2>
      </div>
      <Space direction="vertical" size={16} style={{ width: '100%' }}>
        <Alert
          type="info"
          showIcon
          message="当前版本仅支持 A 股单标的日线回测"
          description="输入 000001、000001.SZ 或 600519.SH 这类代码即可。数据源固定为 AkShare，回测执行会在安全子进程中完成。"
        />
        <Card style={{ maxWidth: 680, background: '#1a1d29', borderColor: '#2a2d45' }}>
          <Form
            layout="vertical"
            onFinish={handleSubmit}
            initialValues={{ initial_capital: 100000, symbol: '000001.SZ' }}
          >
            <Form.Item
              name="symbol"
              label="A 股代码"
              rules={[
                { required: true, message: '请输入 A 股代码' },
                {
                  validator: (_, value) => {
                    if (!value) {
                      return Promise.resolve();
                    }
                    const normalized = String(value).trim().toUpperCase();
                    if (/^\d{6}(\.(SH|SZ|BJ))?$/.test(normalized)) {
                      return Promise.resolve();
                    }
                    return Promise.reject(new Error('请输入 000001 或 000001.SZ 这类代码'));
                  },
                },
              ]}
            >
              <Input placeholder="例如 000001.SZ 或 600519.SH" />
            </Form.Item>
            <Form.Item
              name="start_date"
              label="开始日期"
              rules={[{ required: true, message: '请选择开始日期' }]}
            >
              <DatePicker style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item
              name="end_date"
              label="结束日期"
              rules={[{ required: true, message: '请选择结束日期' }]}
            >
              <DatePicker style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item
              name="initial_capital"
              label="初始资金"
              rules={[{ required: true, message: '请输入初始资金' }]}
            >
              <InputNumber
                style={{ width: '100%' }}
                min={1000}
                step={10000}
                formatter={(value) => `${value}`.replace(/\B(?=(\d{3})+(?!\d))/g, ',')}
              />
            </Form.Item>
            {loading ? (
              <Alert
                type="warning"
                showIcon
                icon={<ClockCircleOutlined />}
                message={`回测${STATUS_LABELS[taskStatus] || taskStatus}`}
                description="系统正在获取 A 股日线数据并在子进程中执行策略，请稍候。"
                style={{ marginBottom: 16 }}
              />
            ) : null}
            <Form.Item style={{ marginBottom: 0 }}>
              <Button
                type="primary"
                htmlType="submit"
                icon={<PlayCircleOutlined />}
                loading={loading}
                block
                size="large"
              >
                开始回测
              </Button>
            </Form.Item>
          </Form>
        </Card>

        <Card title="最近回测" style={{ background: '#1a1d29', borderColor: '#2a2d45' }}>
          <Typography.Paragraph type="secondary" style={{ marginTop: -4 }}>
            最近 6 条任务会按时间倒序展示，失败任务也可以直接进入报告页查看原因。
          </Typography.Paragraph>
          <Table
            dataSource={history}
            columns={historyColumns}
            rowKey="id"
            loading={historyLoading}
            pagination={false}
            locale={{ emptyText: '还没有回测记录' }}
          />
        </Card>
      </Space>
    </div>
  );
}
