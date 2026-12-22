import { get, patch } from './apiClient'
export const alertService = { list: (params) => get('/alerts', { params }), acknowledge: (id) => patch(`/alerts/${id}/acknowledge`), resolve: (id) => patch(`/alerts/${id}/resolve`) }
