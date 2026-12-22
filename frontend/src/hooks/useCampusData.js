import { useQuery } from '@tanstack/react-query'
import { dataProvider } from '../services/dataProvider'

export function useCampusData(key, params) {
  const fetcher = dataProvider[key]
  return useQuery({ queryKey: ['campus', key, params || {}], queryFn: () => fetcher(params), enabled: Boolean(fetcher), staleTime: 30_000, retry: 1 })
}
