import { Navigate, Route, Routes } from 'react-router-dom';
import { Layout } from './components/Layout';
import { HomePage } from './pages/HomePage';
import { LoginPage } from './pages/LoginPage';
import { MyPartiesPage } from './pages/MyPartiesPage';
import { PartyBuilderPage } from './pages/PartyBuilderPage';
import { RegisterPage } from './pages/RegisterPage';
import { VendorsPage } from './pages/VendorsPage';
import { useAuth } from './auth/AuthContext';
import type { ReactNode } from 'react';

function RequireAuth({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return null;
  if (!user) return <Navigate to="/prijava" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/ponuda/:slug" element={<VendorsPage />} />
        <Route path="/prijava" element={<LoginPage />} />
        <Route path="/registracija" element={<RegisterPage />} />
        <Route
          path="/graditelj"
          element={
            <RequireAuth>
              <PartyBuilderPage />
            </RequireAuth>
          }
        />
        <Route
          path="/moja-slavlja"
          element={
            <RequireAuth>
              <MyPartiesPage />
            </RequireAuth>
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
