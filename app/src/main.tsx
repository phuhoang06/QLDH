import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from './App'
import { createSupabaseApi } from './lib/api'
import { supabase } from './lib/supabase'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App api={createSupabaseApi(supabase)} />
  </StrictMode>,
)
