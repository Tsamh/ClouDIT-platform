// Types partages, refletant les structures renvoyees par l'API backend.

export interface User {
  id: string
  email: string
  username: string
  role: string
  created_at: string | null
  notify_email?: boolean
}

export interface GpuDevice {
  index: number
  node_id: string
  global_id: string
  name: string
  total_memory_mb: number
  used_memory_mb: number
  free_memory_mb: number
  utilization_percent: number
  temperature_c: number | null
  compute_capability: number | null
}

export interface Placement {
  node_id: string
  device_indices: number[]
}

export interface JobSpec {
  job_type: string
  params: Record<string, any>
  dataset_ref: string | null
}

export interface ResourceRequest {
  gpu_count: number
  min_vram_mb: number
  max_runtime_seconds: number
}

export interface UserLimits {
  max_executions_per_day: number | null
  memory_mb: number | null
  cpus: number | null
}

export interface AdminUser extends User {
  limits: UserLimits | null
  active_jobs: number
}

export interface AdminDefaults {
  active_users: number
  total_memory_mb: number
  total_cpus: number
  memory_mb_default: number
  cpus_default: number
  max_executions_default: number
}

export interface Quota {
  limit: number
  used: number
  remaining: number
  retry_at: string | null
}

export interface Job {
  id: string
  owner_id: string
  spec: JobSpec
  resource_request: ResourceRequest
  status: string
  progress: number
  placement: Placement | null
  result: any
  error: string | null
  created_at: string
  started_at: string | null
  finished_at: string | null
}

export interface RunningJob extends Job {
  username: string
}
