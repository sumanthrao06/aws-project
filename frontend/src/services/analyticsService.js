import { get } from './apiClient'
export const analyticsService = { dashboard: (params) => get('/analytics/dashboard', { params }), energy: (params) => get('/analytics/energy', { params }), environment: (params) => get('/analytics/environment', { params }), occupancy: (params) => get('/analytics/occupancy', { params }) }
