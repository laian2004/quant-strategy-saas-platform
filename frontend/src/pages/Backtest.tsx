import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button, DatePicker, InputNumber, Form, Card, message, Spin } from 'antd';
import { PlayCircleOutlined } from '@ant-design/icons';
import api from '../services/api';
import type { BacktestResult } from '../types';

export default function Backtest() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (values: {
    start_date: any;
    end_date: any;
    initial_capital: number;
  }) => {
    setLoading(true);
    try {
      const params = {
        start_date: values.start_date.format('YYYY-MM-DD'),
        end_date: values.end_date.format('YYYY-MM-DD'),
        initial_capital: values.initial_capital,
      };
      const { data } = await api.post<BacktestResult>('/backtest/submit', {
        strategy_id: Number(id),
        params,
      });
      message.success('回测已提交');
      // Poll for completion
      const poll = setInterval(async () => {
        try {
          const res = await api.get<BacktestResult>(`/backtest/status/${data.id}`);
          if (res.data.status === 'completed' || res.data.status === 'failed') {
            clearInterval(poll);
            setLoading(false);
            if (res.data.status === 'completed') {
              navigate(`/report/${data.id}`);
            } else {
              message.error('回测失败');
            }
          }
        } catch {
          clearInterval(poll);
          setLoading(false);
        }
      }, 1000);
    } catch {
      message.error('提交回测失败');
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <h2>回测配置</h2>
      </div>
      <Card style={{ maxWidth: 600, background: '#1a1d29', borderColor: '#2a2d45' }}>
        <Spin spinning={loading} tip="回测运行中...">
          <Form
            layout="vertical"
            onFinish={handleSubmit}
            initialValues={{ initial_capital: 100000 }}
          >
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
                formatter={(v) => `${v}`.replace(/\B(?=(\d{3})+(?!\d))/g, ',')}
              />
            </Form.Item>
            <Form.Item>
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
        </Spin>
      </Card>
    </div>
  );
}
