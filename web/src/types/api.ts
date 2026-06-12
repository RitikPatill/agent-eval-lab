export interface RunItem {
  id: string;
  dataset: string;
  agent: string;
  created_at: string;
  avg_score: number | null;
  has_regression: boolean;
}

export interface ScoreDelta {
  axis: string;
  score_a: number;
  score_b: number;
  delta: number;
  just_a: string;
  just_b: string;
}

export interface TaskCompare {
  task_id: string;
  prompt: string;
  deltas: ScoreDelta[];
  has_regression: boolean;
}

export interface CompareResponse {
  run_a: RunItem;
  run_b: RunItem;
  tasks: TaskCompare[];
  regression_count: number;
}
