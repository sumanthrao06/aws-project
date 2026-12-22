import { dashboard, energy, environment, occupancy } from '../data/mockData'
import { analyticsService } from './analyticsService'
import { buildingService } from './buildingService'
import { sensorService } from './sensorService'
import { alertService } from './alertService'
import { localCampus } from './localCampus'

const mocks = import.meta.env.VITE_USE_MOCKS !== 'false'
export const dataProvider = {
  dashboard: () => mocks ? Promise.resolve({ ...dashboard, metrics: localCampus.analytics() }) : analyticsService.dashboard(),
  buildings: (params) => mocks ? Promise.resolve(localCampus.getBuildings()) : buildingService.list(params),
  sensors: (params) => mocks ? Promise.resolve(localCampus.getSensors()) : sensorService.list(params),
  alerts: (params) => mocks ? Promise.resolve(localCampus.getAlerts()) : alertService.list(params),
  energy: (params) => mocks ? Promise.resolve(energy) : analyticsService.energy(params),
  environment: (params) => mocks ? Promise.resolve(environment) : analyticsService.environment(params),
  occupancy: (params) => mocks ? Promise.resolve(occupancy) : analyticsService.occupancy(params),
}
