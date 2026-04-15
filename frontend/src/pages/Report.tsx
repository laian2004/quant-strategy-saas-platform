import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { Alert, Card, Col, Descriptions, Empty, Row, Spin, Tag, Typography, message } from 'antd';
import ReactECharts from 'echarts-for-react';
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

export default function Report() {
  const { id } = useParams();
  const [report, setReport] = useState<BacktestResult | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let disposed = false;
    let timer: number | undefined;

    const fetchReport = async () => {
      try {
        const { data } = await api.get<BacktestResult>(`/backtest/report/${id}`);
        if (disposed) {
          return;
        }
        setReport(data);
        setLoading(false);
        if (data.status === 'pending' || data.status === 'running') {
          timer = window.setTimeout(fetchReport, 1500);
        }
      } catch {
        if (!disposed) {
          message.error('加载报告失败');
          setLoading(false);
        }
      }
    };

    fetchReport();
    return () => {
      disposed = true;
      if (timer) {
        window.clearTimeout(timer);
      }
    };
  }, [id]);

  if (loading && !report) {
    return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  }
  if (!report) {
    return <Empty description="暂无回测数据" />;
  }

  const meta = report.result?.meta;
  const metrics = report.result?.metrics;
  const equityCurve = report.result?.equity_curve || [];
  const dates = report.result?.dates || [];
  const priceData = report.result?.price_data || [];
  const displaySymbol = meta?.symbol || report.params?.symbol || '-';
  const displayRange = meta
    ? `${meta.data_start} ~ ${meta.data_end}`
    : report.params
      ? `${report.params.start_date} ~ ${report.params.end_date}`
      : '-';

  const descriptions = [
    { key: 'symbol', label: '标的代码', children: displaySymbol },
    { key: 'market', label: '市场', children: meta?.market || report.params?.market || 'cn_equity' },
    { key: 'source', label: '数据源', children: meta?.data_source || report.params?.data_source || 'akshare' },
    { key: 'range', label: '数据区间', children: displayRange },
    { key: 'points', label: '数据点数', children: meta?.data_points ?? '-' },
    { key: 'capital', label: '初始资金', children: report.params?.initial_capital ? `¥${report.params.initial_capital.toLocaleString()}` : '-' },
  ];

  const equityOption = report.result ? {
    backgroundColor: 'transparent',
    title: { text: '权益曲线', textStyle: { color: '#e0e0e0', fontSize: 16 } },
    tooltip: { trigger: 'axis' as const },
    xAxis: { type: 'category' as const, data: dates, axisLabel: { color: '#888' }, axisLine: { lineStyle: { color: '#2a2d45' } } },
    yAxis: { type: 'value' as const, axisLabel: { color: '#888' }, splitLine: { lineStyle: { color: '#1e2235' } } },
    series: [{
      name: '权益',
      type: 'line',
      data: equityCurve,
      smooth: true,
      lineStyle: { color: '#1890ff', width: 2 },
      areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: 'rgba(24,144,255,0.3)' }, { offset: 1, color: 'rgba(24,144,255,0.02)' }] } },
    }],
    grid: { left: 60, right: 20, top: 50, bottom: 30 },
  } : null;

  const priceOption = report.result ? {
    backgroundColor: 'transparent',
    title: { text: '价格走势', textStyle: { color: '#e0e0e0', fontSize: 16 } },
    tooltip: { trigger: 'axis' as const },
    xAxis: { type: 'category' as const, data: dates, axisLabel: { color: '#888' }, axisLine: { lineStyle: { color: '#2a2d45' } } },
    yAxis: { type: 'value' as const, axisLabel: { color: '#888' }, splitLine: { lineStyle: { color: '#1e2235' } } },
    series: [{
      name: '收盘价',
      type: 'line',
      data: priceData.map((point) => point.close),
      smooth: true,
      lineStyle: { color: '#52c41a', width: 2 },
    }],
    grid: { left: 60, right: 20, top: 50, bottom: 30 },
  } : null;

  const metricCards = metrics ? [
    { label: '总收益率', value: `${metrics.total_return}%`, cls: metrics.total_return >= 0 ? 'positive' : 'negative' },
    { label: '年化收益', value: `${metrics.annual_return}%`, cls: metrics.annual_return >= 0 ? 'positive' : 'negative' },
    { label: '夏普比率', value: `${metrics.sharpe_ratio}`, cls: 'neutral' },
    { label: 'Sortino', value: `${metrics.sortino_ratio}`, cls: 'neutral' },
    { label: 'Calmar', value: `${metrics.calmar_ratio}`, cls: 'neutral' },
    { label: '最大回撤', value: `${metrics.max_drawdown}%`, cls: 'negative' },
    { label: '胜率', value: `${metrics.win_rate}%`, cls: 'neutral' },
    { label: '最终权益', value: `¥${metrics.final_equity.toLocaleString()}`, cls: 'neutral' },
  ] : [];

  return (
    <div>
      <div className="page-header">
        <h2>回测报告</h2>
        <Tag color={STATUS_COLORS[report.status] || 'default'}>
          {STATUS_LABELS[report.status] || report.status}
        </Tag>
      </div>
      <Card style={{ marginBottom: 16, background: '#1a1d29', borderColor: '#2a2d45' }}>
        <Descriptions column={3} items={descriptions} />
      </Card>

      {report.status === 'failed' ? (
        <Alert
          type="error"
          showIcon
          message="回测执行失败"
          description={report.error_message || '系统未返回更多失败信息。'}
          style={{ marginBottom: 16 }}
        />
      ) : null}

      {report.status === 'pending' || report.status === 'running' ? (
        <Alert
          type="info"
          showIcon
          message="回测仍在执行"
          description="页面会自动刷新结果。你现在看到的是最新状态。"
          style={{ marginBottom: 16 }}
        />
      ) : null}

      {report.result ? (
        <>
          <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
            {metricCards.map((metric) => (
              <Col xs={12} md={8} xl={6} key={metric.label}>
                <div className="metric-card">
                  <div className="label">{metric.label}</div>
                  <div className={`value ${metric.cls}`}>{metric.value}</div>
                </div>
              </Col>
            ))}
          </Row>
          <Row gutter={[16, 16]}>
            <Col span={24}>
              <div className="chart-container">
                <ReactECharts option={equityOption!} style={{ height: 350 }} />
              </div>
            </Col>
            <Col span={24}>
              <div className="chart-container">
                <ReactECharts option={priceOption!} style={{ height: 350 }} />
              </div>
            </Col>
          </Row>
        </>
      ) : (
        <Card style={{ background: '#1a1d29', borderColor: '#2a2d45' }}>
          <Empty
            description={
              <Typography.Text type="secondary">
                {report.status === 'failed' ? '本次任务没有生成可展示的报告数据。' : '结果尚未准备完成。'}
              </Typography.Text>
            }
          />
        </Card>
      )}
    </div>
  );
}
