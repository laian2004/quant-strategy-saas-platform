import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { Row, Col, Spin, message, Tag } from 'antd';
import ReactECharts from 'echarts-for-react';
import api from '../services/api';
import type { BacktestResult } from '../types';

export default function Report() {
  const { id } = useParams();
  const [report, setReport] = useState<BacktestResult | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get<BacktestResult>(`/backtest/report/${id}`)
      .then(({ data }) => { setReport(data); setLoading(false); })
      .catch(() => { message.error('加载报告失败'); setLoading(false); });
  }, [id]);

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  if (!report || !report.result) return <div>暂无数据</div>;

  const { metrics, equity_curve, dates, price_data } = report.result;

  const equityOption = {
    backgroundColor: 'transparent',
    title: { text: '权益曲线', textStyle: { color: '#e0e0e0', fontSize: 16 } },
    tooltip: { trigger: 'axis' as const },
    xAxis: { type: 'category' as const, data: dates, axisLabel: { color: '#888' }, axisLine: { lineStyle: { color: '#2a2d45' } } },
    yAxis: { type: 'value' as const, axisLabel: { color: '#888' }, splitLine: { lineStyle: { color: '#1e2235' } } },
    series: [{
      name: '权益',
      type: 'line',
      data: equity_curve,
      smooth: true,
      lineStyle: { color: '#1890ff', width: 2 },
      areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: 'rgba(24,144,255,0.3)' }, { offset: 1, color: 'rgba(24,144,255,0.02)' }] } },
    }],
    grid: { left: 60, right: 20, top: 50, bottom: 30 },
  };

  const priceOption = {
    backgroundColor: 'transparent',
    title: { text: '价格走势', textStyle: { color: '#e0e0e0', fontSize: 16 } },
    tooltip: { trigger: 'axis' as const },
    xAxis: { type: 'category' as const, data: dates, axisLabel: { color: '#888' }, axisLine: { lineStyle: { color: '#2a2d45' } } },
    yAxis: { type: 'value' as const, axisLabel: { color: '#888' }, splitLine: { lineStyle: { color: '#1e2235' } } },
    series: [{
      name: '收盘价',
      type: 'line',
      data: price_data.map((p) => p.close),
      smooth: true,
      lineStyle: { color: '#52c41a', width: 2 },
    }],
    grid: { left: 60, right: 20, top: 50, bottom: 30 },
  };

  const metricCards = [
    { label: '总收益率', value: `${metrics.total_return}%`, cls: metrics.total_return >= 0 ? 'positive' : 'negative' },
    { label: '年化收益', value: `${metrics.annual_return}%`, cls: metrics.annual_return >= 0 ? 'positive' : 'negative' },
    { label: '夏普比率', value: `${metrics.sharpe_ratio}`, cls: 'neutral' },
    { label: '最大回撤', value: `${metrics.max_drawdown}%`, cls: 'negative' },
    { label: '胜率', value: `${metrics.win_rate}%`, cls: 'neutral' },
    { label: '最终权益', value: `¥${metrics.final_equity.toLocaleString()}`, cls: 'neutral' },
  ];

  return (
    <div>
      <div className="page-header">
        <h2>回测报告</h2>
        <Tag color={report.status === 'completed' ? 'green' : 'red'}>{report.status}</Tag>
      </div>
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        {metricCards.map((m) => (
          <Col span={4} key={m.label}>
            <div className="metric-card">
              <div className="label">{m.label}</div>
              <div className={`value ${m.cls}`}>{m.value}</div>
            </div>
          </Col>
        ))}
      </Row>
      <Row gutter={[16, 16]}>
        <Col span={24}>
          <div className="chart-container">
            <ReactECharts option={equityOption} style={{ height: 350 }} />
          </div>
        </Col>
        <Col span={24}>
          <div className="chart-container">
            <ReactECharts option={priceOption} style={{ height: 350 }} />
          </div>
        </Col>
      </Row>
    </div>
  );
}
