import { useState, useEffect, useRef, useCallback } from 'react'

export default function usePolling(fetchFn, interval = 5000) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const mountedRef = useRef(true)
  const fetchRef = useRef(fetchFn)

  fetchRef.current = fetchFn

  const execute = useCallback(async () => {
    try {
      const result = await fetchRef.current()
      if (mountedRef.current) {
        setData(result)
        setError(null)
        setLoading(false)
      }
    } catch (err) {
      if (mountedRef.current) {
        setError(err)
        setLoading(false)
      }
    }
  }, [])

  useEffect(() => {
    mountedRef.current = true
    execute()
    const timer = setInterval(execute, interval)

    return () => {
      mountedRef.current = false
      clearInterval(timer)
    }
  }, [execute, interval])

  return { data, loading, error, refetch: execute }
}
