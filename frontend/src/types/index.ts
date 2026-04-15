export interface User {
  id: number;
  username: string;
  email: string;
  created_at?: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Strategy {
  id: number;
  name: string;
  description: string;
  code: string;
  user_id: number;
  created_at?: string;
  updated_at?: string;
}

export interface StrategyCreate {
  name: string;
  description?: string;
  code: string;
}

export interface BacktestParams {
  symbol: string;
  market?: string;
  data_source?: string;
  start_date: string;
  end_date: string;
  initial_capital: number;
}

export interface BacktestSubmit {
  strategy_id: number;
  params: BacktestParams;
}

export interface BacktestMetrics {
  total_return: number;
  annual_return: number;
  sharpe_ratio: number;
  sortino_ratio: number;
  calmar_ratio: number;
  max_drawdown: number;
  win_rate: number;
  total_trades: number;
  final_equity: number;
}

export interface PriceData {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  symbol: string;
}

export interface BacktestMeta {
  symbol: string;
  market: string;
  data_source: string;
  data_points: number;
  data_start: string;
  data_end: string;
}

export interface BacktestPayload {
  metrics: BacktestMetrics;
  equity_curve: number[];
  dates: string[];
  price_data: PriceData[];
  meta: BacktestMeta;
}

export interface BacktestResult {
  id: number;
  strategy_id: number;
  status: 'pending' | 'running' | 'completed' | 'failed' | string;
  params?: BacktestParams;
  result?: BacktestPayload;
  error_message?: string;
  created_at?: string;
  completed_at?: string;
}

export interface TemplateItem {
  id: string;
  name: string;
  description: string;
  category: string;
  code: string;
}
