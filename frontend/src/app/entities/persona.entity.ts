export interface IPersona {
  id: string;
  workspace_id: string;
  name: string;
  description: string;
  age_range: string | null;
  preferred_channels: string[] | null;
  pain_points: string[] | null;
  is_ai_generated: boolean;
  created_at: string;
  updated_at: string;
}

export interface ICreatePersonaInput {
  name: string;
  description: string;
  age_range?: string;
  preferred_channels?: string[];
  pain_points?: string[];
}

export type IUpdatePersonaInput = Partial<ICreatePersonaInput>;
