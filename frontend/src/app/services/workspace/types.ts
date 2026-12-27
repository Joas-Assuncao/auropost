export interface Workspace {
  id: string;
  name: string;
  industry: string;
  organization_id: string;
}

export interface PersonaData {
  id: string;
  name: string;
  description: string;
  age_range: string | null;
  preferred_channels: string[] | null;
  pain_points: string[] | null;
  is_ai_generated: boolean;
}

export interface OnboardingProfileData {
  business_description: string;
  products_services: string;
  competitors: string;
  visual_identity: string;
  voice_tones: string[] | null;
  color_palette: string[] | null;
  visual_style: string | null;
  approved_vocabulary: string[] | null;
  forbidden_terms: string[] | null;
  positioning: string | null;
  ai_generated_fields: Record<string, boolean> | null;
  analysis_status: string;
  personas: PersonaData[];
  anchor_image_url: string | null;
  anchor_description: string | null;
  anchor_status: 'pending' | 'processing' | 'done' | 'failed';
  logo_url: string | null;
  logo_description: string | null;
  logo_status: string;
}

export interface WorkspaceDetail extends Workspace {
  onboarding: OnboardingProfileData | null;
}

export interface CreateWorkspaceInput {
  name: string;
  industry: string;
}

export interface UpdateWorkspaceInput {
  name?: string;
  industry?: string;
  business_description?: string;
  products_services?: string;
  competitors?: string;
  visual_identity?: string;
  positioning?: string;
  visual_style?: string;
  voice_tones?: string[];
  color_palette?: string[];
  approved_vocabulary?: string[];
  forbidden_terms?: string[];
  logo_url?: string;
}
