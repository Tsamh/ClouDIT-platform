import { createContext, useContext, useState, useCallback } from 'react'
import type { ReactNode } from 'react'
import api from '@/lib/api'
import type { User } from '@/lib/types'

// Contexte d'authentification : conserve le jeton et l'utilisateur (persistes dans
// localStorage), et expose login / register / logout branches sur l'API JWT.
interface AuthContextValue {
  token: string | null
  user: User | null
  login: (identifier: string, password: string) => Promise<User>
  register: (email: string, username: string, password: string) => Promise<User>
  logout: () => void
  updateUser: (u: User) => void
}

const AuthContext = createContext<AuthContextValue>(null as unknown as AuthContextValue)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('cloudit_token'))
  const [user, setUser] = useState<User | null>(() => {
    const raw = localStorage.getItem('cloudit_user')
    return raw ? (JSON.parse(raw) as User) : null
  })

  const persist = useCallback((tok: string, usr: User) => {
    setToken(tok)
    setUser(usr)
    localStorage.setItem('cloudit_token', tok)
    localStorage.setItem('cloudit_user', JSON.stringify(usr))
  }, [])

  const login = useCallback(async (identifier: string, password: string) => {
    const { data } = await api.post('/auth/login', { identifier, password })
    persist(data.token, data.user)
    return data.user as User
  }, [persist])

  const register = useCallback(async (email: string, username: string, password: string) => {
    await api.post('/auth/register', { email, username, password })
    return login(email, password)
  }, [login])

  const logout = useCallback(() => {
    setToken(null)
    setUser(null)
    localStorage.removeItem('cloudit_token')
    localStorage.removeItem('cloudit_user')
  }, [])

  const updateUser = useCallback((u: User) => {
    setUser(u)
    localStorage.setItem('cloudit_user', JSON.stringify(u))
  }, [])

  return (
    <AuthContext.Provider value={{ token, user, login, register, logout, updateUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
