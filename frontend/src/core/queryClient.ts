import { QueryClient } from '@tanstack/react-query'

/** Cache das chamadas ao Python, compartilhado (trocar idioma/pacote invalida tudo). */
export const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false } },
})
