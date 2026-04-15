import { Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import Login from './pages/Login';
import Strategies from './pages/Strategies';
import Editor from './pages/Editor';
import Backtest from './pages/Backtest';
import Report from './pages/Report';
import Templates from './pages/Templates';
import { useAuth } from './hooks/useAuth';

function PrivateRoute({ children }: { children: React.ReactNode }) {
  const { token } = useAuth();
  return token ? <>{children}</> : <Navigate to="/login" />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/"
        element={
          <PrivateRoute>
            <Layout />
          </PrivateRoute>
        }
      >
        <Route index element={<Navigate to="/strategies" />} />
        <Route path="strategies" element={<Strategies />} />
        <Route path="editor/:id?" element={<Editor />} />
        <Route path="backtest/:id" element={<Backtest />} />
        <Route path="report/:id" element={<Report />} />
        <Route path="templates" element={<Templates />} />
      </Route>
    </Routes>
  );
}
