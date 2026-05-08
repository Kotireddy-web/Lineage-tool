const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const api = {
  async uploadSql(files: File[]) {
    const formData = new FormData();
    files.forEach(file => formData.append('files', file));
    const res = await fetch(`${API_BASE}/api/upload/sql`, {
      method: 'POST',
      body: formData,
    });
    return res.json();
  },

  async getGraph() {
    const res = await fetch(`${API_BASE}/api/graph/full`);
    return res.json();
  },

  async analyzeImpact(nodeName: string, type: string) {
    const res = await fetch(`${API_BASE}/api/impact/analyze?name=${encodeURIComponent(nodeName)}&type=${type}`);
    return res.json();
  },

  async parseAsync(sql: string, dialect: string = 'postgres') {
    const res = await fetch(`${API_BASE}/api/parser/async/paste`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ sql, dialect }),
    });
    return res.json();
  },

  async getJobStatus(jobId: string) {
    const res = await fetch(`${API_BASE}/api/parser/jobs/${jobId}`);
    return res.json();
  },

  async getAIReport(node: string, nodeType: string = 'Table') {
    const res = await fetch(`${API_BASE}/api/ai/report`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ node, node_type: nodeType }),
    });
    return res.json();
  },

  async getLineageExplanation(node: string) {
    const res = await fetch(`${API_BASE}/api/ai/explain/${node}`);
    return res.json();
  }
};
