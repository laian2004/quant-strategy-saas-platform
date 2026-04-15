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
  sharpe_ratio: number;
  max_drawdown: number;
  win_rate: number;
  total_trades: number;
  final_equity: number;
  annual_return: number;
}

export interface BacktestResult {
  id: number;
  strategy_id: number;
  status: string;
  params?: BacktestParams;
  result?: {
    metrics: BacktestMetrics;
    equity_curve: number[];
    dates: string[];
    price_data: PriceData[];
  };
  error_message?: string;
  created_at?: string;
  completed_at?: string;
}

export interface PriceData {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface TemplateItem {
  id: string;
  name: string;
  description: string;
  category: string;
  code: string;
}
