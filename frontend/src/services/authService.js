import { post } from './apiClient'
export const authService = {
  login: (credentials) => post('/auth/login', credentials),
  me: () => import('./apiClient').then(({ get }) => get('/auth/me')),
  logout: () => { localStorage.removeItem('campusToken'); localStorage.removeItem('campusUser') },
}
