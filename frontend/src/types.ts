export interface Message {
  id: string;
  role: "user" | "assistant" | "error";
  content: string;
  chartBase64?: string;
}

export interface ChatResponse {
  reply: string;
  has_chart_data: boolean;
}

export interface ChartResponse {
  image_base64: string;
}

export interface StatusResponse {
  status: string;
  message: string;
}
