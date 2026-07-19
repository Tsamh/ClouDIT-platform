import axios from 'axios'

// Client HTTP unique. baseURL '/api' : proxifie vers Flask (dev via Vite, prod via nginx).
// Le jeton JWT est ajoute automatiquement ; une reponse 401 deconnecte l'utilisateur.
const api = axios.create({ baseURL: '/api' })

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('cloudit_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('cloudit_token')
      localStorage.removeItem('cloudit_user')
      if (window.location.pathname !== '/auth') {
        window.location.href = '/auth'
      }
    }
    return Promise.reject(error)
  }
)

export default api
