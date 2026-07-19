import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { ThemeProvider } from '@/context/ThemeContext'
import { AuthProvider } from '@/context/AuthContext'
import { ViewProvider } from '@/context/ViewContext'
import { QuotaProvider } from '@/context/QuotaContext'
import { CodeRunProvider } from '@/context/CodeRunContext'
import { ProtectedRoute } from '@/components/ProtectedRoute'
import { AppShell } from '@/components/AppShell'
import { Auth } from '@/pages/Auth'
import { Dashboard } from '@/pages/Dashboard'
import { JobDetail } from '@/pages/JobDetail'

// Fournisseurs (theme + auth + vue) puis routeur. Les routes protegees passent par
// ProtectedRoute (jeton requis) puis AppShell (barre laterale commune). La section
// affichee dans le tableau de bord est pilotee par ViewContext (via la sidebar).
export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <QuotaProvider>
        <CodeRunProvider>
        <ViewProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/auth" element={<Auth />} />
              <Route element={<ProtectedRoute />}>
                <Route element={<AppShell />}>
                  <Route path="/" element={<Dashboard />} />
                  <Route path="/jobs/:id" element={<JobDetail />} />
                </Route>
              </Route>
            </Routes>
          </BrowserRouter>
        </ViewProvider>
        </CodeRunProvider>
        </QuotaProvider>
      </AuthProvider>
    </ThemeProvider>
  )
}
