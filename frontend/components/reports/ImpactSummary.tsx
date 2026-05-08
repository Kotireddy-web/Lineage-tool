import React from 'react';
import { AlertTriangle, Shield, Target, Zap } from 'lucide-react';

interface ImpactSummaryProps {
  blastRadius: number;
  maxDepth: number;
  severity: string;
}

const ImpactSummary: React.FC<ImpactSummaryProps> = ({ blastRadius, maxDepth, severity }) => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
      <div className="p-4 bg-slate-900/50 border border-slate-800 rounded-xl">
        <div className="flex items-center gap-3 mb-2">
          <Target className="w-5 h-5 text-blue-400" />
          <span className="text-sm font-medium text-slate-400">Blast Radius</span>
        </div>
        <div className="text-2xl font-bold text-white">{blastRadius} Nodes</div>
      </div>
      
      <div className="p-4 bg-slate-900/50 border border-slate-800 rounded-xl">
        <div className="flex items-center gap-3 mb-2">
          <Zap className="w-5 h-5 text-purple-400" />
          <span className="text-sm font-medium text-slate-400">Max Depth</span>
        </div>
        <div className="text-2xl font-bold text-white">{maxDepth} Layers</div>
      </div>

      <div className="p-4 bg-slate-900/50 border border-slate-800 rounded-xl">
        <div className="flex items-center gap-3 mb-2">
          <AlertTriangle className={`w-5 h-5 ${severity === 'Critical' ? 'text-red-400' : 'text-orange-400'}`} />
          <span className="text-sm font-medium text-slate-400">System Risk</span>
        </div>
        <div className="text-2xl font-bold text-white">{severity}</div>
      </div>
    </div>
  );
};

export default ImpactSummary;
