import React from 'react';
import { CheckCircle2, ChevronRight } from 'lucide-react';

interface RecommendationPanelProps {
  recommendations: string[];
}

const RecommendationPanel: React.FC<RecommendationPanelProps> = ({ recommendations }) => {
  return (
    <div className="p-6 bg-slate-900/30 border border-slate-800 rounded-xl">
      <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
        <CheckCircle2 className="w-5 h-5 text-green-400" />
        Recommended Actions
      </h3>
      <div className="space-y-3">
        {recommendations.map((rec, index) => (
          <div key={index} className="flex gap-3 items-start p-3 bg-slate-900/50 rounded-lg border border-slate-800/50">
            <ChevronRight className="w-4 h-4 text-slate-500 mt-1 shrink-0" />
            <span className="text-slate-300 text-sm leading-relaxed">{rec}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

export default RecommendationPanel;
