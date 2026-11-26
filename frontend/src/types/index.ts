export interface UserProfile {
  phone?: string | null;
  location?: string | null;
  farm_size_acres?: number | null;
  primary_crops?: string | null;
  soil_type?: string | null;
  bio?: string | null;
  updated_at?: string | null;
}

export interface User {
  id: number;
  email: string;
  full_name: string;
  is_active: boolean;
  created_at: string;
  profile?: UserProfile | null;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface TopPredictionItem {
  raw_label: string;
  plant_name: string;
  disease_name: string;
  confidence: number;
}

export interface DiseasePrediction {
  id: number;
  image_filename: string;
  plant_name: string;
  disease_name: string;
  raw_label: string;
  confidence: number;
  is_healthy: boolean;
  is_uncertain: boolean;
  uncertainty_reason?: string | null;
  symptoms: string[];
  management_practices: string[];
  prevention_tips: string[];
  top_predictions: TopPredictionItem[];
  disclaimer: string;
  created_at: string;
}

export interface CropRecommendation {
  id: number;
  nitrogen: number;
  phosphorus: number;
  potassium: number;
  temperature: number;
  humidity: number;
  ph: number;
  rainfall: number;
  recommended_crop: string;
  confidence: number;
  top_crops: { crop: string; confidence: number }[];
  suitable_conditions: Record<string, string>;
  cultivation_guidance: string[];
  disclaimer: string;
  created_at: string;
}

export interface NutrientItem {
  value: number;
  unit: string;
  status: "Low" | "Optimal" | "High";
  optimal_range: string;
}

export interface SoilAnalysis {
  id: number;
  nitrogen: number;
  phosphorus: number;
  potassium: number;
  ph: number;
  moisture?: number | null;
  soil_type?: string | null;
  fertility_status: string;
  fertility_score: number;
  ph_interpretation: string;
  nutrient_status: {
    nitrogen: NutrientItem;
    phosphorus: NutrientItem;
    potassium: NutrientItem;
  };
  deficiencies: string[];
  suitable_crops: string[];
  recommendations: string[];
  analysis_method: string;
  transparency_note: string;
  created_at: string;
}

export interface WeatherData {
  location: string;
  country?: string | null;
  temperature_c: number;
  feels_like_c: number;
  humidity: number;
  wind_speed_ms: number;
  condition: string;
  description: string;
  rain_1h_mm?: number | null;
  clouds_pct?: number | null;
  icon?: string | null;
  farming_guidance: string[];
  source: string;
  fetched_at: string;
}

export interface DashboardSummary {
  total_disease_scans: number;
  total_crop_recommendations: number;
  total_soil_analyses: number;
  healthy_scans: number;
  diseased_scans: number;
  recent_disease_predictions: DiseasePrediction[];
  recent_crop_recommendations: CropRecommendation[];
  recent_soil_analyses: SoilAnalysis[];
}
