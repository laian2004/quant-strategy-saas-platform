import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button, Space, message, Input } from 'antd';
import { SaveOutlined, PlayCircleOutlined } from '@ant-design/icons';
import Editor from '@monaco-editor/react';
import api from '../services/api';
import type { Strategy } from '../types';

const DEFAULT_CODE = `def strategy(prices, capital):
    """
    编写你的策略逻辑。
    prices: list[dict] - 每日OHLCV数据
    capital: float - 初始资金
    返回: list[float] - 每日权益曲线
    """
    position = 0
    cash = capital
    equity_curve = []

    for i, bar in enumerate(prices):
        # 在此编写交易逻辑
        equity = cash + position * bar["close"]
        equity_curve.append(equity)

    return equity_curve
`;

export default function EditorPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [strategy, setStrategy] = useState<Strategy | null>(null);
  const [code, setCode] = useState(DEFAULT_CODE);
  const [name, setName] = useState('');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (id) {
      api.get<Strategy>(`/strategies/${id}`).then(({ data }) => {
        setStrategy(data);
        setCode(data.code);
        setName(data.name);
      }).catch(() => message.error('加载策略失败'));
    }
  }, [id]);

  const handleSave = async () => {
    setSaving(true);
    try {
      if (strategy) {
        await api.put(`/strategies/${strategy.id}`, { code, name });
        message.success('保存成功');
      } else {
        const { data } = await api.post<Strategy>('/strategies/', {
          name: name || '未命名策略',
          description: '',
          code,
        });
        setStrategy(data);
        message.success('创建成功');
        navigate(`/editor/${data.id}`, { replace: true });
      }
    } catch {
      message.error('保存失败');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <Space>
          <Input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="策略名称"
            style={{ width: 240, background: '#1a1d29', borderColor: '#2a2d45' }}
          />
        </Space>
        <Space>
          <Button icon={<SaveOutlined />} onClick={handleSave} loading={saving}>
            保存
          </Button>
          {strategy && (
            <Button
              type="primary"
              icon={<PlayCircleOutlined />}
              onClick={() => navigate(`/backtest/${strategy.id}`)}
            >
              运行回测
            </Button>
          )}
        </Space>
      </div>
      <div className="editor-container">
        <Editor
          height="calc(100vh - 240px)"
          language="python"
          theme="vs-dark"
          value={code}
          onChange={(v) => setCode(v || '')}
          options={{
            fontSize: 14,
            minimap: { enabled: true },
            scrollBeyondLastLine: false,
            automaticLayout: true,
            tabSize: 4,
            wordWrap: 'on',
            padding: { top: 16 },
          }}
        />
      </div>
    </div>
  );
}
