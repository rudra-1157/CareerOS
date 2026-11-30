import React from 'react';
import { NavLink, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  LayoutDashboard,
  Bot,
  Briefcase,
  FileCheck2,
  Building2,
  Target,
  Code2,
  FileText,
  Github,
  ShieldCheck,
  FolderGit2,
  Milestone,
  Settings,
  GraduationCap,
  Users,
  LogOut
} from 'lucide-react';

const studentNavSections = [
  {
    title: 'Overview',
    items: [
      { path: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
      { path: '/mentor', label: 'AI Mentor', icon: Bot, badge: 'AI' }
    ]
  },
  {
    title: 'Placement & Jobs',
    items: [
      { path: '/jobs', label: 'Job Portal', icon: Briefcase },
      { path: '/applications', label: 'My Applications', icon: FileCheck2 },
      { path: '/companies', label: 'Recruiter Hub', icon: Building2 }
    ]
  },
  {
    title: 'Skills & Evidence',
    items: [
      { path: '/career', label: 'Career Intelligence', icon: Target },
      { path: '/coding', label: 'Coding Arena', icon: Code2 },
      { path: '/resume', label: 'Resume ATS', icon: FileText },
      { path: '/github', label: 'GitHub Audit', icon: Github },
      { path: '/passport', label: 'Skill Passport', icon: ShieldCheck },
      { path: '/projects', label: 'Projects', icon: FolderGit2 },
      { path: '/roadmap', label: 'Roadmap', icon: Milestone }
    ]
  },
  {
    title: 'Account',
    items: [
      { path: '/settings', label: 'Settings', icon: Settings }
    ]
  }
];

const facultyNavSections = [
  {
    title: 'Faculty Command',
    items: [
      { path: '/faculty', label: 'Faculty Dashboard', icon: GraduationCap },
      { path: '/companies', label: 'Candidate Discovery', icon: Users }
    ]
  },
  {
    title: 'Account',
    items: [
      { path: '/settings', label: 'Settings', icon: Settings }
    ]
  }
];

const adminNavSections = [
  {
    title: 'Administration',
    items: [
      { path: '/admin', label: 'Admin Command', icon: ShieldCheck },
      { path: '/companies', label: 'Placement Drives', icon: Building2 }
    ]
  },
  {
    title: 'Account',
    items: [
      { path: '/settings', label: 'Settings', icon: Settings }
    ]
  }
];

const Sidebar = () => {
  const { userRole, currentUser, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const sections = userRole === 'faculty'
    ? facultyNavSections
    : userRole === 'admin'
    ? adminNavSections
    : studentNavSections;

  const roleBadge = userRole === 'faculty'
    ? 'Faculty'
    : userRole === 'admin'
    ? 'Admin'
    : 'Student';

  const handleLogout = () => {
    logout();
    navigate('/login', { replace: true });
  };

  return (
    <aside className="w-[68px] md:w-[240px] bg-[#0c132a] text-slate-200 p-3 md:p-4 fixed inset-y-0 left-0 z-30 transition-all duration-200 flex flex-col justify-between border-r border-[#1a2342] shadow-2xl overflow-y-auto scrollbar-thin scrollbar-thumb-slate-800">
      <div className="space-y-4">
        {/* Brand Header */}
        <div className="px-2 pt-2">
          <div className="hidden md:flex items-center justify-between">
            <div className="text-[22px] font-extrabold tracking-tight text-white flex items-center gap-1.5">
              <span>Career</span>
              <span className="text-[#4f78ff] bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">OS</span>
            </div>
            <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-indigo-500/10 text-indigo-300 border border-indigo-500/20">
              {roleBadge}
            </span>
          </div>

          <div className="block md:hidden text-center text-xl font-black text-indigo-400">
            COS
          </div>

          <p className="hidden md:block text-[11px] text-slate-400 mt-0.5 font-normal truncate">
            First Year → Placement
          </p>
        </div>

        {/* Grouped Navigation */}
        <nav className="space-y-4 pt-1">
          {sections.map((section, idx) => (
            <div key={idx} className="space-y-1">
              {section.title && (
                <div className="hidden md:block px-2.5 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-400/90 select-none">
                  {section.title}
                </div>
              )}
              <div className="space-y-0.5">
                {section.items.map((item) => {
                  const Icon = item.icon;
                  const isActive = location.pathname === item.path;

                  return (
                    <NavLink
                      key={item.path}
                      to={item.path}
                      title={item.label}
                      className={`group relative flex items-center gap-3 px-2.5 py-2 md:py-2 rounded-xl text-left cursor-pointer transition-all duration-150 text-[13px] font-medium justify-center md:justify-start ${
                        isActive
                          ? 'bg-gradient-to-r from-indigo-600/90 to-blue-600/90 text-white font-semibold shadow-md shadow-indigo-600/20 ring-1 ring-white/10'
                          : 'text-slate-300 hover:bg-[#162144] hover:text-white'
                      }`}
                    >
                      <Icon className={`w-4 h-4 shrink-0 transition-transform group-hover:scale-110 ${isActive ? 'text-white' : 'text-slate-400 group-hover:text-slate-200'}`} />
                      <span className="hidden md:inline truncate">{item.label}</span>
                      
                      {item.badge && (
                        <span className="hidden md:inline ml-auto text-[9px] font-black uppercase px-1.5 py-0.2 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-400/30">
                          {item.badge}
                        </span>
                      )}

                      {/* Active indicator bar on mobile */}
                      {isActive && (
                        <span className="block md:hidden absolute left-0 w-1 h-5 bg-indigo-400 rounded-r-full" />
                      )}
                    </NavLink>
                  );
                })}
              </div>
            </div>
          ))}
        </nav>
      </div>

      {/* User Footer & Logout Button */}
      <div className="pt-3 mt-4 border-t border-[#1a2342] flex flex-col gap-2 shrink-0">
        <div
          onClick={() => navigate('/profile')}
          className="hidden md:flex items-center gap-2.5 p-2 rounded-xl bg-[#111a38] hover:bg-[#18244c] border border-[#1e2a52] cursor-pointer transition-all"
        >
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-500 to-blue-600 text-white font-black text-xs flex items-center justify-center shadow-inner shrink-0">
            {currentUser?.initials || (currentUser?.name ? currentUser.name.slice(0, 2).toUpperCase() : 'CO')}
          </div>
          <div className="truncate flex-1 min-w-0">
            <div className="text-xs font-bold text-white truncate">
              {currentUser?.name || 'Student Account'}
            </div>
            <div className="text-[10px] text-slate-400 capitalize truncate">
              {currentUser?.target_role || 'Candidate'}
            </div>
          </div>
        </div>

        <button
          onClick={handleLogout}
          className="flex items-center gap-2.5 w-full p-2 rounded-xl text-left cursor-pointer transition-all text-xs font-medium text-slate-400 hover:bg-rose-950/30 hover:text-rose-300 hover:border-rose-900/40 border border-transparent justify-center md:justify-start"
          title="Sign Out"
        >
          <LogOut className="w-4 h-4 text-rose-400 shrink-0" />
          <span className="hidden md:inline font-semibold">Sign Out</span>
        </button>
      </div>
    </aside>
  );
};

export default Sidebar;
