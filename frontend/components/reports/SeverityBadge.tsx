import React from 'react';

interface SeverityBadgeProps {
  severity: 'Low' | 'Medium' | 'High' | 'Critical';
}

const SeverityBadge: React.FC<SeverityBadgeProps> = ({ severity }) => {
  const getColors = () => {
    switch (severity) {
      case 'Critical':
        return 'bg-red-500/20 text-red-400 border-red-500/50';
      case 'High':
        return 'bg-orange-500/20 text-orange-400 border-orange-500/50';
      case 'Medium':
        return 'bg-yellow-500/20 text-yellow-400 border-yellow-500/50';
      case 'Low':
        return 'bg-green-500/20 text-green-400 border-green-500/50';
      default:
        return 'bg-slate-500/20 text-slate-400 border-slate-500/50';
    }
  };

  return (
    <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold border ${getColors()}`}>
      {severity}
    </span>
  );
};

export default SeverityBadge;
