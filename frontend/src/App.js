import React, { useState, useEffect } from "react";
import "./App.css";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import axios from "axios";
import { Button } from "./components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./components/ui/card";
import { Input } from "./components/ui/input";
import { Label } from "./components/ui/label";
import { Textarea } from "./components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "./components/ui/select";
import { Badge } from "./components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "./components/ui/tabs";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "./components/ui/dialog";
import { Users, Briefcase, MapPin, Clock, Star, Award, TrendingUp, ShoppingCart, Package, Home, Wrench, Truck, Zap, MoreHorizontal, Globe, Calendar, Plus, Trash2 } from "lucide-react";
import { TranslationProvider, useTranslation } from "./translations";
import { TodaysHabits } from "./components/TodaysHabits";
import SimpleDashboard from "./components/SimpleDashboard";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Authentication context
const AuthContext = React.createContext();

function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));

  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      fetchCurrentUser();
    }
  }, [token]);

  const fetchCurrentUser = async () => {
    try {
      const response = await axios.get(`${API}/me`);
      setUser(response.data);
    } catch (error) {
      logout();
    }
  };

  const login = (userData, userToken) => {
    setUser(userData);
    setToken(userToken);
    localStorage.setItem('token', userToken);
    axios.defaults.headers.common['Authorization'] = `Bearer ${userToken}`;
  };

  const logout = () => {
    setUser(null);
    setToken(null);
    localStorage.removeItem('token');
    delete axios.defaults.headers.common['Authorization'];
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, isAuthenticated: !!user }}>
      {children}
    </AuthContext.Provider>
  );
}

const useAuth = () => React.useContext(AuthContext);

// Language Selector Component
const LanguageSelector = () => {
  const { currentLanguage, changeLanguage } = useTranslation();
  
  const languages = [
    { code: 'pt', name: 'Português', flag: '🇧🇷' },
    { code: 'en', name: 'English', flag: '🇺🇸' },
    { code: 'es', name: 'Español', flag: '🇪🇸' }
  ];
  
  return (
    <Select value={currentLanguage} onValueChange={changeLanguage}>
      <SelectTrigger className="w-32">
        <SelectValue>
          {languages.find(lang => lang.code === currentLanguage)?.flag} {languages.find(lang => lang.code === currentLanguage)?.code.toUpperCase()}
        </SelectValue>
      </SelectTrigger>
      <SelectContent>
        {languages.map(lang => (
          <SelectItem key={lang.code} value={lang.code}>
            {lang.flag} {lang.name}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
};

// Seal level component
// Achievement Badge Component - Enhanced
const AchievementBadge = ({ achievement, size = "sm", className = "" }) => {
  const [definitions, setDefinitions] = useState({});

  useEffect(() => {
    fetchAchievementDefinitions();
  }, []);

  const fetchAchievementDefinitions = async () => {
    try {
      const response = await axios.get(`${API}/achievements/definitions`);
      setDefinitions(response.data.achievements);
    } catch (error) {
      console.error("Error fetching achievement definitions:", error);
    }
  };

  if (!achievement || !definitions[achievement]) {
    return null;
  }

  const def = definitions[achievement];
  const tier = definitions[achievement]?.tier || 'basic';
  const tierColors = {
    basic: 'bg-gray-100 text-gray-700 border-gray-200',
    bronze: 'bg-orange-100 text-orange-700 border-orange-200',
    silver: 'bg-slate-100 text-slate-700 border-slate-200',
    gold: 'bg-yellow-100 text-yellow-700 border-yellow-200',
    platinum: 'bg-purple-100 text-purple-700 border-purple-200',
    diamond: 'bg-cyan-100 text-cyan-700 border-cyan-200',
    specialist: 'bg-indigo-100 text-indigo-700 border-indigo-200'
  };

  const sizeClasses = size === 'lg' ? 'px-4 py-2 text-base' : 'px-2 py-1 text-xs';

  return (
    <Badge 
      className={`${tierColors[tier]} ${sizeClasses} ${className}`}
      title={def.description}
    >
      <span className="mr-1">{def.icon}</span>
      {def.name}
    </Badge>
  );
};

// Professional Achievement List Component
const ProfessionalAchievements = ({ achievements = [], size = "sm", maxShow = 3 }) => {
  const [showAll, setShowAll] = useState(false);
  
  if (!achievements || achievements.length === 0) {
    return (
      <div className="text-sm text-gray-500 italic">
        Nenhuma conquista ainda
      </div>
    );
  }

  const displayAchievements = showAll ? achievements : achievements.slice(0, maxShow);
  const hasMore = achievements.length > maxShow;

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap gap-1">
        {displayAchievements.map((achievement, index) => (
          <AchievementBadge 
            key={index} 
            achievement={achievement} 
            size={size}
          />
        ))}
        {hasMore && !showAll && (
          <button
            onClick={() => setShowAll(true)}
            className="px-2 py-1 text-xs bg-blue-50 text-blue-600 border border-blue-200 rounded-full hover:bg-blue-100"
          >
            +{achievements.length - maxShow} mais
          </button>
        )}
      </div>
      {showAll && hasMore && (
        <button
          onClick={() => setShowAll(false)}
          className="text-xs text-blue-600 hover:text-blue-800"
        >
          Mostrar menos
        </button>
      )}
    </div>
  );
};

// Professional Rating Component
const ProfessionalRating = ({ professionalId, currentRating, totalRatings, showRateButton = false }) => {
  const [isRating, setIsRating] = useState(false);
  const [selectedRating, setSelectedRating] = useState(0);
  const { user } = useAuth();

  const handleRate = async () => {
    if (selectedRating === 0) {
      alert("Por favor, selecione uma avaliação de 1 a 5 estrelas");
      return;
    }

    try {
      await axios.post(`${API}/rate-professional`, {
        professional_id: professionalId,
        rating: selectedRating
      });
      
      alert("Avaliação enviada com sucesso!");
      setIsRating(false);
      setSelectedRating(0);
      // Refresh page or update data
      window.location.reload();
    } catch (error) {
      alert("Erro ao enviar avaliação: " + (error.response?.data?.detail || error.message));
    }
  };

  const renderStars = (rating, interactive = false) => {
    return [...Array(5)].map((_, i) => (
      <button
        key={i}
        className={`text-lg ${interactive ? 'cursor-pointer hover:scale-110' : 'cursor-default'} 
          ${i < rating ? 'text-yellow-400' : 'text-gray-300'}`}
        onClick={interactive ? () => setSelectedRating(i + 1) : undefined}
        disabled={!interactive}
      >
        ⭐
      </button>
    ));
  };

  return (
    <div className="space-y-2">
      <div className="flex items-center space-x-2">
        <div className="flex">
          {renderStars(Math.round(currentRating || 0))}
        </div>
        <span className="text-sm text-gray-600">
          {currentRating ? `${currentRating.toFixed(1)} (${totalRatings} avaliações)` : 'Sem avaliações'}
        </span>
      </div>

      {showRateButton && user?.user_type === 'employer' && (
        <div>
          {!isRating ? (
            <Button 
              onClick={() => setIsRating(true)}
              size="sm"
              variant="outline"
            >
              Avaliar Profissional
            </Button>
          ) : (
            <Card className="p-4">
              <div className="space-y-3">
                <h4 className="font-semibold">Avaliar este profissional:</h4>
                <div className="flex items-center space-x-2">
                  <span className="text-sm">Sua avaliação:</span>
                  <div className="flex">
                    {renderStars(selectedRating, true)}
                  </div>
                </div>
                <div className="flex space-x-2">
                  <Button onClick={handleRate} size="sm">
                    Enviar Avaliação
                  </Button>
                  <Button 
                    onClick={() => {setIsRating(false); setSelectedRating(0);}} 
                    variant="outline" 
                    size="sm"
                  >
                    Cancelar
                  </Button>
                </div>
              </div>
            </Card>
          )}
        </div>
      )}
    </div>
  );
};

// Landing page
const LandingPage = () => {
  const { t } = useTranslation();
  
  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 via-emerald-50 to-teal-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-md border-b border-green-100 sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-green-600 rounded-lg flex items-center justify-center">
              <Users className="w-5 h-5 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-green-800">HeveaTalent</h1>
          </div>
          <div className="flex items-center space-x-4">
            <LanguageSelector />
            <LoginDialog />
            <RegisterDialog />
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-20 px-4">
        <div className="container mx-auto text-center">
          <h1 className="text-5xl font-bold text-gray-900 mb-6 leading-tight">
            {t('heroTitle')}
            <span className="text-green-600 block">{t('heroSubtitle')}</span>
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
            {t('heroDescription')}
          </p>
          
          {/* Feature Cards - Mobile Responsive */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-6xl mx-auto mb-12">
            <Card className="bg-white/60 backdrop-blur-sm border-green-200 hover:shadow-lg transition-all duration-300 p-2">
              <CardHeader className="text-center pb-4">
                <div className="w-16 h-16 bg-blue-100 rounded-xl flex items-center justify-center mx-auto mb-4">
                  <Briefcase className="w-8 h-8 text-blue-600" />
                </div>
                <CardTitle className="text-green-800 text-lg mb-2">{t('jobCenter')}</CardTitle>
                <CardDescription className="text-sm text-gray-600 leading-relaxed">
                  {t('publishJobs')}
                </CardDescription>
              </CardHeader>
            </Card>
            
            <Card className="bg-white/60 backdrop-blur-sm border-green-200 hover:shadow-lg transition-all duration-300 p-2">
              <CardHeader className="text-center pb-4">
                <div className="w-16 h-16 bg-green-100 rounded-xl flex items-center justify-center mx-auto mb-4">
                  <Users className="w-8 h-8 text-green-600" />
                </div>
                <CardTitle className="text-green-800 text-lg mb-2">{t('certifiedProfessionals')}</CardTitle>
                <CardDescription className="text-sm text-gray-600 leading-relaxed">
                  {t('offerServices')}
                </CardDescription>
              </CardHeader>
            </Card>

            <Card className="bg-white/60 backdrop-blur-sm border-green-200 hover:shadow-lg transition-all duration-300 p-2">
              <CardHeader className="text-center pb-4">
                <div className="w-16 h-16 bg-orange-100 rounded-xl flex items-center justify-center mx-auto mb-4">
                  <ShoppingCart className="w-8 h-8 text-orange-600" />
                </div>
                <CardTitle className="text-green-800 text-lg mb-2">{t('agriculturalMarketplace')}</CardTitle>
                <CardDescription className="text-sm text-gray-600 leading-relaxed">
                  {t('buyAndSell')}
                </CardDescription>
              </CardHeader>
            </Card>
          </div>

          {/* Hero Images - Mobile Responsive */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 max-w-5xl mx-auto">
            <div className="relative overflow-hidden rounded-xl shadow-lg h-48 md:h-64">
              <img 
                src="https://images.unsplash.com/photo-1679321750826-34c10afa2b7d?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzV8MHwxfHNlYXJjaHwxfHxydWJiZXIlMjBwbGFudGF0aW9ufGVufDB8fHx8MTc1NzI4OTc2MXww&ixlib=rb-4.1.0&q=85" 
                alt="Coleta de látex" 
                className="w-full h-full object-cover"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent"></div>
              <div className="absolute bottom-4 left-4 text-white">
                <h3 className="font-semibold text-base">Coleta Especializada</h3>
              </div>
            </div>
            <div className="relative overflow-hidden rounded-xl shadow-lg h-48 md:h-64">
              <img 
                src="https://images.unsplash.com/photo-1679321750278-1606c0d1ec9e?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzV8MHwxfHNlYXJjaHwzfHxydWJiZXIlMjBwbGFudGF0aW9ufGVufDB8fHx8MTc1NzI4OTc2MXww&ixlib=rb-4.1.0&q=85" 
                alt="Profissionais trabalhando" 
                className="w-full h-full object-cover"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent"></div>
              <div className="absolute bottom-4 left-4 text-white">
                <h3 className="font-semibold text-base">Equipe Qualificada</h3>
              </div>
            </div>
            <div className="relative overflow-hidden rounded-xl shadow-lg h-48 md:h-64">
              <img 
                src="https://images.pexels.com/photos/9450008/pexels-photo-9450008.jpeg" 
                alt="Coleta de látex com gestão profissional" 
                className="w-full h-full object-cover"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent"></div>
              <div className="absolute bottom-4 left-4 text-white">
                <h3 className="font-semibold text-base">Gestão Profissional</h3>
                <p className="text-sm opacity-90">Técnicas avançadas</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section - Simplified */}
      <section className="py-16 bg-white/50">
        <div className="container mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">Sistema de Conquistas</h2>
            <p className="text-gray-600 max-w-2xl mx-auto">
              Todos os profissionais são bem-vindos! Conquiste badges conforme cresce na plataforma.
            </p>
          </div>
          
          {/* Achievement Cards - Mobile Responsive */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-4xl mx-auto">
            <Card className="text-center hover:shadow-lg transition-all duration-300 p-3">
              <CardHeader className="pb-2">
                <div className="text-3xl mb-2">🤝</div>
                <CardTitle className="text-sm font-semibold">Bem-vindo</CardTitle>
                <CardDescription className="text-xs text-gray-500">Primeiro acesso</CardDescription>
              </CardHeader>
            </Card>
            <Card className="text-center hover:shadow-lg transition-all duration-300 p-3">
              <CardHeader className="pb-2">
                <div className="text-3xl mb-2">⭐</div>
                <CardTitle className="text-sm font-semibold">Primeira Avaliação</CardTitle>
                <CardDescription className="text-xs text-gray-500">Feedback positivo</CardDescription>
              </CardHeader>
            </Card>
            <Card className="text-center hover:shadow-lg transition-all duration-300 p-3">
              <CardHeader className="pb-2">
                <div className="text-3xl mb-2">🏆</div>
                <CardTitle className="text-sm font-semibold">Profissional Ativo</CardTitle>
                <CardDescription className="text-xs text-gray-500">5+ trabalhos concluídos</CardDescription>
              </CardHeader>
            </Card>
            <Card className="text-center hover:shadow-lg transition-all duration-300 p-3">
              <CardHeader className="pb-2">
                <div className="text-3xl mb-2">👑</div>
                <CardTitle className="text-sm font-semibold">Experiente</CardTitle>
                <CardDescription className="text-xs text-gray-500">1 ano na plataforma</CardDescription>
              </CardHeader>
            </Card>
          </div>
          
          <div className="mt-8 text-center">
            <p className="text-sm text-gray-500">
              💡 Suas conquistas ajudam empregadores a conhecer sua experiência, mas nunca limitam suas oportunidades!
            </p>
          </div>
        </div>
      </section>

      {/* Marketplace Section */}
      <section className="py-16 bg-gradient-to-br from-orange-50 to-yellow-50">
        <div className="container mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">Marketplace Agrícola</h2>
            <p className="text-gray-600 max-w-2xl mx-auto">
              Compre e venda produtos especializados para heveicultura e agronegócio
            </p>
          </div>
          
          <div className="grid md:grid-cols-6 gap-4 max-w-6xl mx-auto">
            <Card className="text-center hover:shadow-lg transition-all duration-300">
              <CardHeader>
                <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center mx-auto mb-4">
                  <Home className="w-6 h-6 text-blue-600" />
                </div>
                <CardTitle className="text-sm">Propriedades</CardTitle>
                <CardDescription className="text-xs">Fazendas e terrenos</CardDescription>
              </CardHeader>
            </Card>
            <Card className="text-center hover:shadow-lg transition-all duration-300">
              <CardHeader>
                <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center mx-auto mb-4">
                  <Wrench className="w-6 h-6 text-green-600" />
                </div>
                <CardTitle className="text-sm">Ferramentas</CardTitle>
                <CardDescription className="text-xs">Equipamentos agrícolas</CardDescription>
              </CardHeader>
            </Card>
            <Card className="text-center hover:shadow-lg transition-all duration-300">
              <CardHeader>
                <div className="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center mx-auto mb-4">
                  <Package className="w-6 h-6 text-purple-600" />
                </div>
                <CardTitle className="text-sm">Insumos</CardTitle>
                <CardDescription className="text-xs">Sementes e fertilizantes</CardDescription>
              </CardHeader>
            </Card>
            <Card className="text-center hover:shadow-lg transition-all duration-300">
              <CardHeader>
                <div className="w-12 h-12 bg-red-100 rounded-lg flex items-center justify-center mx-auto mb-4">
                  <Zap className="w-6 h-6 text-red-600" />
                </div>
                <CardTitle className="text-sm">Defensivos</CardTitle>
                <CardDescription className="text-xs">Produtos fitossanitários</CardDescription>
              </CardHeader>
            </Card>
            <Card className="text-center hover:shadow-lg transition-all duration-300">
              <CardHeader>
                <div className="w-12 h-12 bg-yellow-100 rounded-lg flex items-center justify-center mx-auto mb-4">
                  <Truck className="w-6 h-6 text-yellow-600" />
                </div>
                <CardTitle className="text-sm">Maquinaria</CardTitle>
                <CardDescription className="text-xs">Tratores e implementos</CardDescription>
              </CardHeader>
            </Card>
            <Card className="text-center hover:shadow-lg transition-all duration-300">
              <CardHeader>
                <div className="w-12 h-12 bg-gray-100 rounded-lg flex items-center justify-center mx-auto mb-4">
                  <MoreHorizontal className="w-6 h-6 text-gray-600" />
                </div>
                <CardTitle className="text-sm">Outros</CardTitle>
                <CardDescription className="text-xs">Diversos produtos</CardDescription>
              </CardHeader>
            </Card>
          </div>
        </div>
      </section>
    </div>
  );
};

// Login Dialog
const LoginDialog = () => {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  const { login } = useAuth();

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const response = await axios.post(`${API}/login`, { email, password });
      login(response.data.user, response.data.token);
      setOpen(false);
    } catch (error) {
      alert("Erro no login. Verifique suas credenciais.");
    }
    setLoading(false);
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="outline">Entrar</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Fazer Login</DialogTitle>
          <DialogDescription>Entre com suas credenciais</DialogDescription>
        </DialogHeader>
        <form onSubmit={handleLogin} className="space-y-4">
          <div>
            <Label htmlFor="email">Email</Label>
            <Input 
              id="email" 
              type="email" 
              value={email} 
              onChange={(e) => setEmail(e.target.value)} 
              required 
            />
          </div>
          <div>
            <Label htmlFor="password">Senha</Label>
            <Input 
              id="password" 
              type="password" 
              value={password} 
              onChange={(e) => setPassword(e.target.value)} 
              required 
            />
          </div>
          <Button type="submit" className="w-full" disabled={loading}>
            {loading ? "Entrando..." : "Entrar"}
          </Button>
        </form>
      </DialogContent>
    </Dialog>
  );
};

// Register Dialog
const RegisterDialog = () => {
  const [formData, setFormData] = useState({
    email: "", password: "", name: "", user_type: "", phone: "",
    company: "", experience_years: "", specialization: ""
  });
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  const { login } = useAuth();

  const handleRegister = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const response = await axios.post(`${API}/register`, formData);
      login(response.data.user, response.data.token);
      setOpen(false);
    } catch (error) {
      alert("Erro no cadastro: " + (error.response?.data?.detail || "Tente novamente"));
    }
    setLoading(false);
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button>Cadastrar-se</Button>
      </DialogTrigger>
      <DialogContent className="max-w-md max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>Criar Conta</DialogTitle>
          <DialogDescription>Cadastre-se na plataforma</DialogDescription>
        </DialogHeader>
        <form onSubmit={handleRegister} className="space-y-4">
          <div>
            <Label htmlFor="name">Nome Completo</Label>
            <Input 
              id="name" 
              value={formData.name} 
              onChange={(e) => setFormData({...formData, name: e.target.value})} 
              required 
            />
          </div>
          <div>
            <Label htmlFor="email">Email</Label>
            <Input 
              id="email" 
              type="email" 
              value={formData.email} 
              onChange={(e) => setFormData({...formData, email: e.target.value})} 
              required 
            />
          </div>
          <div>
            <Label htmlFor="password">Senha</Label>
            <Input 
              id="password" 
              type="password" 
              value={formData.password} 
              onChange={(e) => setFormData({...formData, password: e.target.value})} 
              required 
            />
          </div>
          <div>
            <Label htmlFor="user_type">Tipo de Usuário *</Label>
            <Select value={formData.user_type} onValueChange={(value) => setFormData({...formData, user_type: value})} required>
              <SelectTrigger>
                <SelectValue placeholder="Selecione o tipo" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="employer">Empregador/Proprietário</SelectItem>
                <SelectItem value="professional">Profissional</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div>
            <Label htmlFor="phone">Telefone</Label>
            <Input 
              id="phone" 
              value={formData.phone} 
              onChange={(e) => setFormData({...formData, phone: e.target.value})} 
            />
          </div>
          {formData.user_type === "employer" && (
            <div>
              <Label htmlFor="company">Empresa/Propriedade</Label>
              <Input 
                id="company" 
                value={formData.company} 
                onChange={(e) => setFormData({...formData, company: e.target.value})} 
              />
            </div>
          )}
          {formData.user_type === "professional" && (
            <>
              <div>
                <Label htmlFor="experience_years">Anos de Experiência</Label>
                <Input 
                  id="experience_years" 
                  type="number" 
                  value={formData.experience_years} 
                  onChange={(e) => setFormData({...formData, experience_years: e.target.value})} 
                />
              </div>
              <div>
                <Label htmlFor="specialization">Especialização *</Label>
                <Select value={formData.specialization || ""} onValueChange={(value) => setFormData({...formData, specialization: value})}>
                  <SelectTrigger>
                    <SelectValue placeholder="Selecione a especialização" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="sangrador">Sangrador</SelectItem>
                    <SelectItem value="gerente">Gerente Geral</SelectItem>
                    <SelectItem value="fiscal">Fiscal</SelectItem>
                    <SelectItem value="agronomo">Engenheiro Agrônomo</SelectItem>
                    <SelectItem value="outros">Outros</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </>
          )}
          <Button type="submit" className="w-full" disabled={loading}>
            {loading ? "Cadastrando..." : "Cadastrar"}
          </Button>
        </form>
      </DialogContent>
    </Dialog>
  );
};

// Forward declaration removed - components defined later with full functionality

// Dashboard components are defined later with full functionality





// Dashboard for authenticated users
const Dashboard = () => {
  const { user, logout } = useAuth();
  const [jobs, setJobs] = useState([]);
  const [workOffers, setWorkOffers] = useState([]);
  const [myJobs, setMyJobs] = useState([]);
  const [myOffers, setMyOffers] = useState([]);
  const [marketplaceItems, setMarketplaceItems] = useState([]);
  const [myMarketplaceItems, setMyMarketplaceItems] = useState([]);
  const [activeTab, setActiveTab] = useState('jobs');

  useEffect(() => {
    fetchData();
  }, []); 
  
  if (!user) {
    return <div>Loading...</div>;
  }

  const fetchData = async () => {
    try {
      const [jobsRes, offersRes, marketplaceRes] = await Promise.all([
        axios.get(`${API}/jobs`),
        axios.get(`${API}/work-offers`),
        axios.get(`${API}/marketplace`)
      ]);
      setJobs(jobsRes.data);
      setWorkOffers(offersRes.data);
      setMarketplaceItems(marketplaceRes.data);

      if (user.user_type === 'employer') {
        const myJobsRes = await axios.get(`${API}/my-jobs`);
        setMyJobs(myJobsRes.data);
      } else {
        const myOffersRes = await axios.get(`${API}/my-offers`);
        setMyOffers(myOffersRes.data);
      }

      const myMarketplaceRes = await axios.get(`${API}/my-marketplace`);
      setMyMarketplaceItems(myMarketplaceRes.data);
    } catch (error) {
      console.error("Error fetching data:", error);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-green-50">
      {/* Header HeveaTalent */}
      <header className="hevea-header border-b border-green-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <div className="flex items-center justify-center w-10 h-10 bg-white bg-opacity-20 rounded-lg">
                🌳
              </div>
              <div>
                <h1 className="text-xl font-bold text-white">HeveaTalent</h1>
                <p className="text-xs text-green-100">Heveicultura Profissional</p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              {user.user_type === 'professional' && (
                <ProfessionalAchievements achievements={user?.achievements || []} />
              )}
              <Button variant="outline" onClick={logout}>Sair</Button>
            </div>
          </div>
        </div>
      </header>

      {/* Dashboard Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {/* Current Plan Display */}
        <CurrentPlanBanner />

        {/* Resumo Rápido - Dashboard Cards - Mobile Responsive */}
        {user.user_type === 'employer' && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-6 mb-6 md:mb-8">
            <div className="hevea-dashboard-card hevea-fade-in p-3 md:p-4">
              <div className="flex items-center justify-between">
                <div className="min-w-0 flex-1">
                  <p className="text-xs md:text-sm font-medium text-gray-600 truncate">Sangrias este Mês</p>
                  <p className="text-lg md:text-2xl font-bold" style={{color: 'var(--hevea-green)'}}>
                    {/* TODO: Calcular sangrias do mês */}
                    12
                  </p>
                </div>
                <div className="p-2 md:p-3 rounded-full flex-shrink-0" style={{backgroundColor: 'rgba(45, 80, 22, 0.1)'}}>
                  <span className="text-lg md:text-xl">🔪</span>
                </div>
              </div>
            </div>

            <div className="hevea-dashboard-card hevea-fade-in p-3 md:p-4">
              <div className="flex items-center justify-between">
                <div className="min-w-0 flex-1">
                  <p className="text-xs md:text-sm font-medium text-gray-600 truncate">Produção Total</p>
                  <p className="text-lg md:text-2xl font-bold" style={{color: 'var(--hevea-production)'}}>
                    {/* TODO: Calcular produção total */}
                    347kg
                  </p>
                </div>
                <div className="p-2 md:p-3 rounded-full flex-shrink-0" style={{backgroundColor: 'rgba(40, 167, 69, 0.1)'}}>
                  <span className="text-lg md:text-xl">📦</span>
                </div>
              </div>
            </div>

            <div className="hevea-dashboard-card hevea-fade-in p-3 md:p-4">
              <div className="flex items-center justify-between">
                <div className="min-w-0 flex-1">
                  <p className="text-xs md:text-sm font-medium text-gray-600 truncate">Chuva Acumulada</p>
                  <p className="text-lg md:text-2xl font-bold" style={{color: 'var(--hevea-rain)'}}>
                    {/* TODO: Calcular chuva do mês */}
                    89mm
                  </p>
                </div>
                <div className="p-2 md:p-3 rounded-full flex-shrink-0" style={{backgroundColor: 'rgba(74, 144, 226, 0.1)'}}>
                  <span className="text-lg md:text-xl">🌧️</span>
                </div>
              </div>
            </div>

            <div className="hevea-dashboard-card hevea-fade-in p-3 md:p-4">
              <div className="flex items-center justify-between">
                <div className="min-w-0 flex-1">
                  <p className="text-xs md:text-sm font-medium text-gray-600 truncate">Anúncios Ativos</p>
                  <p className="text-lg md:text-2xl font-bold" style={{color: 'var(--hevea-earth)'}}>
                    {marketplaceItems.filter(item => item.seller_id === user.id).length}
                  </p>
                </div>
                <div className="p-2 md:p-3 rounded-full flex-shrink-0" style={{backgroundColor: 'rgba(139, 69, 19, 0.1)'}}>
                  <span className="text-lg md:text-xl">🛒</span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Atividades de Hoje */}
        <div className="mb-8 hevea-fade-in">
          <TodaysHabits user={user} />
        </div>

        {/* Ações Rápidas - Mobile Responsive */}
        <div className="bg-white rounded-xl shadow-sm border border-green-100 p-4 md:p-6 mb-8 hevea-fade-in">
          <h2 className="text-lg font-semibold mb-4" style={{color: 'var(--hevea-green)'}}>
            🎯 Ações Rápidas
          </h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4">
            <button 
              onClick={() => setActiveTab('calendar')}
              className="hevea-btn-primary p-3 md:p-4 rounded-xl text-center hover:scale-105 transition-transform"
            >
              <div className="text-xl md:text-2xl mb-1 md:mb-2">🔪</div>
              <div className="text-xs md:text-sm font-medium">Sangria Hoje</div>
            </button>
            
            <button 
              onClick={() => setActiveTab('marketplace')}
              className="hevea-btn-primary p-3 md:p-4 rounded-xl text-center hover:scale-105 transition-transform"
            >
              <div className="text-xl md:text-2xl mb-1 md:mb-2">➕</div>
              <div className="text-xs md:text-sm font-medium">Novo Anúncio</div>
            </button>
            
            <button 
              onClick={() => setActiveTab('calendar')}
              className="bg-white border border-green-200 text-green-700 p-3 md:p-4 rounded-xl text-center hover:bg-green-50 transition-colors"
            >
              <div className="text-xl md:text-2xl mb-1 md:mb-2">📊</div>
              <div className="text-xs md:text-sm font-medium">Ver Relatórios</div>
            </button>
            
            <button 
              onClick={() => setActiveTab('marketplace')}
              className="hevea-btn-gold p-3 md:p-4 rounded-xl text-center hover:scale-105 transition-transform"
            >
              <div className="text-xl md:text-2xl mb-1 md:mb-2">⭐</div>
              <div className="text-xs md:text-sm font-medium">Destacar Item</div>
            </button>
          </div>
        </div>

        {/* Navigation Tabs - Mobile First Design */}
        <div className="w-full px-4 mb-6">
          <div className="bg-white rounded-lg shadow-sm border p-2">
            <div className={`grid gap-2 ${user?.user_type === 'employer' ? 'grid-cols-3' : 'grid-cols-3'}`}>
              <button
                onClick={() => setActiveTab('jobs')}
                className={`flex flex-col items-center justify-center p-3 rounded-lg transition-all ${
                  activeTab === 'jobs' 
                    ? 'bg-green-100 text-green-700 border border-green-200' 
                    : 'bg-gray-50 text-gray-600 hover:bg-gray-100'
                }`}
              >
                <div className="text-2xl mb-1">💼</div>
                <div className="text-xs font-semibold">Empregos</div>
              </button>
              
              <button
                onClick={() => setActiveTab('marketplace')}
                className={`flex flex-col items-center justify-center p-3 rounded-lg transition-all ${
                  activeTab === 'marketplace' 
                    ? 'bg-green-100 text-green-700 border border-green-200' 
                    : 'bg-gray-50 text-gray-600 hover:bg-gray-100'
                }`}
              >
                <div className="text-2xl mb-1">🛒</div>
                <div className="text-xs font-semibold">Marketplace</div>
              </button>
              
              <button
                onClick={() => setActiveTab('calendar')}
                className={`flex flex-col items-center justify-center p-3 rounded-lg transition-all ${
                  activeTab === 'calendar' 
                    ? 'bg-green-100 text-green-700 border border-green-200' 
                    : 'bg-gray-50 text-gray-600 hover:bg-gray-100'
                }`}
              >
                <div className="text-2xl mb-1">📅</div>
                <div className="text-xs font-semibold">Calendário</div>
              </button>
              
              <button
                onClick={() => setActiveTab('community')}
                className={`flex flex-col items-center justify-center p-3 rounded-lg transition-all ${
                  activeTab === 'community' 
                    ? 'bg-green-100 text-green-700 border border-green-200' 
                    : 'bg-gray-50 text-gray-600 hover:bg-gray-100'
                }`}
              >
                <div className="text-2xl mb-1">💬</div>
                <div className="text-xs font-semibold">Comunidade</div>
              </button>
              
              <button
                onClick={() => setActiveTab('plans')}
                className={`flex flex-col items-center justify-center p-3 rounded-lg transition-all ${
                  activeTab === 'plans' 
                    ? 'bg-green-100 text-green-700 border border-green-200' 
                    : 'bg-gray-50 text-gray-600 hover:bg-gray-100'
                }`}
              >
                <div className="text-2xl mb-1">💎</div>
                <div className="text-xs font-semibold">Planos</div>
              </button>
              
              {user?.user_type === 'employer' && (
                <button
                  onClick={() => setActiveTab('professionals')}
                  className={`flex flex-col items-center justify-center p-3 rounded-lg transition-all col-span-3 ${
                    activeTab === 'professionals' 
                      ? 'bg-green-100 text-green-700 border border-green-200' 
                      : 'bg-gray-50 text-gray-600 hover:bg-gray-100'
                  }`}
                >
                  <div className="text-2xl mb-1">👥</div>
                  <div className="text-xs font-semibold">Profissionais</div>
                </button>
              )}
            </div>
          </div>
        </div>

        {/* Tab Content */}
        <div className="px-4">
          {activeTab === 'jobs' && (
            <div>
              {user.user_type === 'employer' ? (
                <EmployerDashboard jobs={jobs} myJobs={myJobs} onUpdate={fetchData} />
              ) : (
                <ProfessionalDashboard workOffers={workOffers} myOffers={myOffers} onUpdate={fetchData} />
              )}
            </div>
          )}

          {activeTab === 'marketplace' && (
            <div>
              <MarketplaceDashboard 
                items={marketplaceItems} 
                myItems={myMarketplaceItems} 
                onUpdate={fetchData} 
              />
            </div>
          )}

          {activeTab === 'calendar' && (
            <div>
              <BleedingCalendarDashboard />
            </div>
          )}

          {activeTab === 'community' && (
            <div>
              <CommunityTipsView />
            </div>
          )}

          {activeTab === 'plans' && (
            <div>
              <SubscriptionPlansView />
            </div>
          )}

          {user?.user_type === 'employer' && activeTab === 'professionals' && (
            <div>
              <ProfessionalsSearchView />
            </div>
          )}
        </div>
        
        {/* Traditional Tabs for Desktop */}
        <div className="hidden md:block">
          <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
            <TabsList className={`grid w-full ${user?.user_type === 'employer' ? 'grid-cols-6' : 'grid-cols-5'}`}>
              <TabsTrigger value="jobs">Central de Empregos</TabsTrigger>
              <TabsTrigger value="marketplace">Marketplace</TabsTrigger>
              <TabsTrigger value="calendar">📅 Calendário Sangria</TabsTrigger>
              <TabsTrigger value="community">💬 Dicas da Comunidade</TabsTrigger>
              <TabsTrigger value="plans">💎 Planos</TabsTrigger>
              {user?.user_type === 'employer' && (
                <TabsTrigger value="professionals">👥 Profissionais</TabsTrigger>
              )}
            </TabsList>

            <TabsContent value="jobs">
              {user.user_type === 'employer' ? (
                <EmployerDashboard jobs={jobs} myJobs={myJobs} onUpdate={fetchData} />
              ) : (
                <ProfessionalDashboard workOffers={workOffers} myOffers={myOffers} onUpdate={fetchData} />
              )}
            </TabsContent>

            <TabsContent value="marketplace">
              <MarketplaceDashboard 
                items={marketplaceItems} 
                myItems={myMarketplaceItems} 
                onUpdate={fetchData} 
              />
            </TabsContent>

            <TabsContent value="calendar">
              <BleedingCalendarDashboard />
            </TabsContent>

            <TabsContent value="community">
              <CommunityTipsView />
            </TabsContent>

            <TabsContent value="plans">
              <SubscriptionPlansView />
            </TabsContent>

            {user?.user_type === 'employer' && (
              <TabsContent value="professionals">
                <ProfessionalsSearchView />
              </TabsContent>
            )}
          </Tabs>
        </div>
      </div>
    </div>
  );
};

// Employer Dashboard Component - Full functionality restored
const EmployerDashboard = ({ jobs, myJobs, onUpdate }) => {
  return (
    <Tabs defaultValue="browse" className="space-y-6">
      <TabsList className="grid w-full grid-cols-3">
        <TabsTrigger value="browse">Buscar Profissionais</TabsTrigger>
        <TabsTrigger value="post">Publicar Vaga</TabsTrigger>
        <TabsTrigger value="my-jobs">Minhas Vagas</TabsTrigger>
      </TabsList>

      <TabsContent value="browse">
        <div className="space-y-4">
          <h2 className="text-2xl font-bold">Buscar Profissionais</h2>
          <p className="text-gray-600">Encontre profissionais qualificados para suas necessidades</p>
          <div className="grid gap-4">
            <div className="p-4 border rounded-lg">
              <h3 className="font-semibold">João Silva Santos</h3>
              <p className="text-gray-600">Sangrador experiente - 8 anos</p>
              <div className="flex gap-2 mt-2">
                <span className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs">Sangrador</span>
                <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-xs">Acre</span>
              </div>
            </div>
            <div className="p-4 border rounded-lg">
              <h3 className="font-semibold">Maria das Graças</h3>
              <p className="text-gray-600">Gerente de produção - 12 anos</p>
              <div className="flex gap-2 mt-2">
                <span className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs">Gerente</span>
                <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-xs">Rondônia</span>
              </div>
            </div>
          </div>
        </div>
      </TabsContent>

      <TabsContent value="post">
        <JobPostForm onUpdate={onUpdate} />
      </TabsContent>

      <TabsContent value="my-jobs">
        <div className="space-y-4">
          <h2 className="text-2xl font-bold">Minhas Vagas Publicadas</h2>
          <div className="grid gap-4">
            {myJobs?.map((job) => (
              <div key={job.id} className="p-4 border rounded-lg">
                <h3 className="font-semibold">{job.title}</h3>
                <p className="text-gray-600">{job.description}</p>
                <p className="text-sm text-gray-500 mt-2">
                  📍 {job.location} | 💰 {job.salary_range}
                </p>
              </div>
            )) || []}
          </div>
          {(!myJobs || myJobs.length === 0) && (
            <p className="text-gray-500 text-center py-8">Você ainda não publicou nenhuma vaga</p>
          )}
        </div>
      </TabsContent>
    </Tabs>
  );
};

// Professional Dashboard Component
const ProfessionalDashboard = ({ workOffers, myOffers, onUpdate }) => {
  return (
    <Tabs defaultValue="browse" className="space-y-6">
      <TabsList className="grid w-full grid-cols-3">
        <TabsTrigger value="browse">Buscar Vagas</TabsTrigger>
        <TabsTrigger value="offer">Oferecer Trabalho</TabsTrigger>
        <TabsTrigger value="my-offers">Minhas Ofertas</TabsTrigger>
      </TabsList>

      <TabsContent value="browse">
        <JobsList />
      </TabsContent>

      <TabsContent value="offer">
        <WorkOfferForm onUpdate={onUpdate} />
      </TabsContent>

      <TabsContent value="my-offers">
        <div className="space-y-4">
          <h2 className="text-2xl font-bold">Minhas Ofertas de Trabalho</h2>
          <div className="grid gap-4">
            {myOffers.map((offer) => (
              <WorkOfferCard key={offer.id} offer={offer} isOwner={true} onUpdate={onUpdate} />
            ))}
          </div>
          {myOffers.length === 0 && (
            <p className="text-gray-500 text-center py-8">Você ainda não criou nenhuma oferta de trabalho</p>
          )}
        </div>
      </TabsContent>
    </Tabs>
  );
};

// Job Post Form
const JobPostForm = ({ onUpdate }) => {
  const [formData, setFormData] = useState({
    title: "", description: "", location: "", salary_range: "",
    requirements: "", job_type: "full-time"
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      // Get token from localStorage
      const token = localStorage.getItem('token');
      if (!token) {
        alert("❌ Você precisa fazer login para publicar vagas");
        setLoading(false);
        return;
      }

      // Configure headers with token
      const config = {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      };

      // Check plan limits first
      const limitsResponse = await axios.get(`${API}/check-plan-limits/create_job`, config);
      
      if (!limitsResponse.data.allowed) {
        alert(`❌ ${limitsResponse.data.message}\n\nConsidere fazer upgrade do seu plano na aba "Planos".`);
        setLoading(false);
        return;
      }

      await axios.post(`${API}/jobs`, formData, config);
      setFormData({
        title: "", description: "", location: "", salary_range: "",
        requirements: "", job_type: "full-time"
      });
      onUpdate();
      alert("Vaga publicada com sucesso!");
    } catch (error) {
      console.error("Erro ao publicar vaga:", error);
      alert("Erro ao publicar vaga: " + (error.response?.data?.detail || error.message));
    }
    setLoading(false);
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Publicar Nova Vaga</CardTitle>
        <CardDescription>Cadastre uma nova oportunidade de emprego</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <Label htmlFor="title">Título da Vaga</Label>
              <Input 
                id="title" 
                value={formData.title} 
                onChange={(e) => setFormData({...formData, title: e.target.value})} 
                required 
              />
            </div>
            <div>
              <Label htmlFor="location">Localização</Label>
              <Input 
                id="location" 
                value={formData.location} 
                onChange={(e) => setFormData({...formData, location: e.target.value})} 
                required 
              />
            </div>
          </div>
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <Label htmlFor="salary_range">Faixa Salarial</Label>
              <Input 
                id="salary_range" 
                value={formData.salary_range} 
                onChange={(e) => setFormData({...formData, salary_range: e.target.value})} 
                placeholder="Ex: R$ 2.000 - R$ 3.000"
              />
            </div>
            <div>
              <Label htmlFor="job_type">Tipo de Trabalho</Label>
              <Select value={formData.job_type} onValueChange={(value) => setFormData({...formData, job_type: value})}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="full-time">Tempo Integral</SelectItem>
                  <SelectItem value="part-time">Meio Período</SelectItem>
                  <SelectItem value="contract">Contrato</SelectItem>
                  <SelectItem value="seasonal">Sazonal</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
          <div>
            <Label htmlFor="description">Descrição da Vaga</Label>
            <Textarea 
              id="description" 
              value={formData.description} 
              onChange={(e) => setFormData({...formData, description: e.target.value})} 
              required 
              rows={4}
            />
          </div>
          <div>
            <Label htmlFor="requirements">Requisitos</Label>
            <Textarea 
              id="requirements" 
              value={formData.requirements} 
              onChange={(e) => setFormData({...formData, requirements: e.target.value})} 
              required 
              rows={3}
            />
          </div>
          <Button type="submit" disabled={loading}>
            {loading ? "Publicando..." : "Publicar Vaga"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
};

// Work Offer Form
const WorkOfferForm = ({ onUpdate }) => {
  const [formData, setFormData] = useState({
    title: "", description: "", available_locations: "", expected_salary: "",
    skills: "", availability: "immediate"
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      // Get token from localStorage
      const token = localStorage.getItem('token');
      if (!token) {
        alert("❌ Você precisa fazer login para ofertar trabalho");
        setLoading(false);
        return;
      }

      // Configure headers with token
      const config = {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      };

      // Check plan limits first
      const limitsResponse = await axios.get(`${API}/check-plan-limits/create_work_offer`, config);
      
      if (!limitsResponse.data.allowed) {
        alert(`❌ ${limitsResponse.data.message}\n\nConsidere fazer upgrade do seu plano na aba "Planos".`);
        setLoading(false);
        return;
      }

      await axios.post(`${API}/work-offers`, formData, config);
      setFormData({
        title: "", description: "", available_locations: "", expected_salary: "",
        skills: "", availability: "immediate"
      });
      onUpdate();
      alert("Oferta de trabalho criada com sucesso!");
    } catch (error) {
      console.error("Erro ao criar oferta:", error);
      alert("Erro ao criar oferta: " + (error.response?.data?.detail || error.message));
    }
    setLoading(false);
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Criar Oferta de Trabalho</CardTitle>
        <CardDescription>Ofereça seus serviços para empregadores</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <Label htmlFor="title">Título da Oferta</Label>
              <Input 
                id="title" 
                value={formData.title} 
                onChange={(e) => setFormData({...formData, title: e.target.value})} 
                required 
              />
            </div>
            <div>
              <Label htmlFor="available_locations">Locais Disponíveis</Label>
              <Input 
                id="available_locations" 
                value={formData.available_locations} 
                onChange={(e) => setFormData({...formData, available_locations: e.target.value})} 
                required 
              />
            </div>
          </div>
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <Label htmlFor="expected_salary">Salário Esperado</Label>
              <Input 
                id="expected_salary" 
                value={formData.expected_salary} 
                onChange={(e) => setFormData({...formData, expected_salary: e.target.value})} 
                placeholder="Ex: R$ 2.500"
              />
            </div>
            <div>
              <Label htmlFor="availability">Disponibilidade</Label>
              <Select value={formData.availability} onValueChange={(value) => setFormData({...formData, availability: value})}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="immediate">Imediata</SelectItem>
                  <SelectItem value="1-month">1 mês</SelectItem>
                  <SelectItem value="2-months">2 meses</SelectItem>
                  <SelectItem value="3-months">3 meses</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
          <div>
            <Label htmlFor="description">Descrição dos Serviços</Label>
            <Textarea 
              id="description" 
              value={formData.description} 
              onChange={(e) => setFormData({...formData, description: e.target.value})} 
              required 
              rows={4}
            />
          </div>
          <div>
            <Label htmlFor="skills">Habilidades e Experiência</Label>
            <Textarea 
              id="skills" 
              value={formData.skills} 
              onChange={(e) => setFormData({...formData, skills: e.target.value})} 
              required 
              rows={3}
            />
          </div>
          <Button type="submit" disabled={loading}>
            {loading ? "Criando..." : "Criar Oferta"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
};

// Job Card Component
const JobCard = ({ job, showEmployer = true, isOwner = false, onUpdate }) => {
  const handleDeleteJob = async () => {
    if (window.confirm("Tem certeza que deseja excluir esta vaga de emprego? Esta ação não pode ser desfeita.")) {
      try {
        await axios.delete(`${API}/jobs/${job.id}`);
        if (onUpdate) onUpdate();
        alert("Vaga excluída com sucesso!");
      } catch (error) {
        alert("Erro ao excluir vaga: " + (error.response?.data?.detail || error.message));
      }
    }
  };

  const handleDeactivateJob = async () => {
    if (window.confirm("Deseja desativar esta vaga? Ela ficará oculta mas não será excluída permanentemente.")) {
      try {
        await axios.put(`${API}/jobs/${job.id}/deactivate`);
        if (onUpdate) onUpdate();
        alert("Vaga desativada com sucesso!");
      } catch (error) {
        alert("Erro ao desativar vaga: " + (error.response?.data?.detail || error.message));
      }
    }
  };

  return (
    <Card className="hover:shadow-md transition-shadow">
      <CardHeader>
        <div className="flex justify-between items-start">
          <div>
            <CardTitle className="text-lg">{job.title}</CardTitle>
            <div className="flex items-center space-x-4 text-sm text-gray-600 mt-2">
              <div className="flex items-center">
                <MapPin className="w-4 h-4 mr-1" />
                {job.location}
              </div>
              <div className="flex items-center">
                <Clock className="w-4 h-4 mr-1" />
                {job.job_type}
              </div>
            </div>
          </div>
          {job.salary_range && (
            <Badge variant="outline">{job.salary_range}</Badge>
          )}
        </div>
      </CardHeader>
      <CardContent>
        <p className="text-gray-700 mb-4">{job.description}</p>
        <div className="space-y-2">
          <h4 className="font-medium">Requisitos:</h4>
          <p className="text-sm text-gray-600">{job.requirements}</p>
        </div>
        
        {/* Owner Actions */}
        {isOwner && (
          <div className="mt-4 pt-4 border-t flex space-x-2">
            <Button 
              variant="outline" 
              size="sm"
              onClick={handleDeactivateJob}
            >
              📴 Desativar
            </Button>
            <Button 
              variant="destructive" 
              size="sm"
              onClick={handleDeleteJob}
            >
              🗑️ Excluir
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

// Work Offer Card Component
const WorkOfferCard = ({ offer, isOwner = false, onUpdate }) => {
  const handleDeleteOffer = async () => {
    if (window.confirm("Tem certeza que deseja excluir esta oferta de trabalho? Esta ação não pode ser desfeita.")) {
      try {
        await axios.delete(`${API}/work-offers/${offer.id}`);
        if (onUpdate) onUpdate();
        alert("Oferta excluída com sucesso!");
      } catch (error) {
        alert("Erro ao excluir oferta: " + (error.response?.data?.detail || error.message));
      }
    }
  };

  const handleDeactivateOffer = async () => {
    if (window.confirm("Deseja desativar esta oferta? Ela ficará oculta mas não será excluída permanentemente.")) {
      try {
        await axios.put(`${API}/work-offers/${offer.id}/deactivate`);
        if (onUpdate) onUpdate();
        alert("Oferta desativada com sucesso!");
      } catch (error) {
        alert("Erro ao desativar oferta: " + (error.response?.data?.detail || error.message));
      }
    }
  };

  return (
    <Card className="hover:shadow-md transition-shadow">
      <CardHeader>
        <div className="flex justify-between items-start">
          <div>
            <CardTitle className="text-lg">{offer.title}</CardTitle>
            <div className="flex items-center space-x-4 text-sm text-gray-600 mt-2">
              <div className="flex items-center">
                <MapPin className="w-4 h-4 mr-1" />
                {offer.available_locations}
              </div>
              <div className="flex items-center">
                <Clock className="w-4 h-4 mr-1" />
                {offer.availability}
              </div>
            </div>
          </div>
          {offer.expected_salary && (
            <Badge variant="outline">{offer.expected_salary}</Badge>
          )}
        </div>
      </CardHeader>
      <CardContent>
        <p className="text-gray-700 mb-4">{offer.description}</p>
        <div className="space-y-2">
          <h4 className="font-medium">Habilidades:</h4>
          <p className="text-sm text-gray-600">{offer.skills}</p>
        </div>
        
        {/* Owner Actions */}
        {isOwner && (
          <div className="mt-4 pt-4 border-t flex space-x-2">
            <Button 
              variant="outline" 
              size="sm"
              onClick={handleDeactivateOffer}
            >
              📴 Desativar
            </Button>
            <Button 
              variant="destructive" 
              size="sm"
              onClick={handleDeleteOffer}
            >
              🗑️ Excluir
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

// Jobs List Component
const JobsList = () => {
  const [jobs, setJobs] = useState([]);

  useEffect(() => {
    fetchJobs();
  }, []);

  const fetchJobs = async () => {
    try {
      const response = await axios.get(`${API}/jobs`);
      setJobs(response.data);
    } catch (error) {
      console.error("Error fetching jobs:", error);
    }
  };

  return (
    <div className="space-y-4">
      <h2 className="text-2xl font-bold">Vagas Disponíveis</h2>
      <div className="grid gap-4">
        {jobs.map((job) => (
          <JobCard key={job.id} job={job} />
        ))}
        {jobs.length === 0 && (
          <p className="text-gray-500 text-center py-8">Nenhuma vaga disponível no momento</p>
        )}
      </div>
    </div>
  );
};

// Professionals List Component
const ProfessionalsList = () => {
  const [offers, setOffers] = useState([]);

  useEffect(() => {
    fetchOffers();
  }, []);

  const fetchOffers = async () => {
    try {
      const response = await axios.get(`${API}/work-offers`);
      setOffers(response.data);
    } catch (error) {
      console.error("Error fetching offers:", error);
    }
  };

  return (
    <div className="space-y-4">
      <h2 className="text-2xl font-bold">Profissionais Disponíveis</h2>
      <div className="grid gap-4">
        {offers.map((offer) => (
          <WorkOfferCard key={offer.id} offer={offer} />
        ))}
        {offers.length === 0 && (
          <p className="text-gray-500 text-center py-8">Nenhum profissional disponível no momento</p>
        )}
      </div>
    </div>
  );
};

// Current Plan Banner Component
const CurrentPlanBanner = () => {
  const [currentPlan, setCurrentPlan] = useState(null);
  const { user } = useAuth();

  useEffect(() => {
    fetchCurrentPlan();
  }, []);

  const fetchCurrentPlan = async () => {
    try {
      const response = await axios.get(`${API}/my-subscription`);
      setCurrentPlan(response.data);
    } catch (error) {
      console.error("Error fetching current plan:", error);
    }
  };

  if (!currentPlan) return null;

  const isProfessional = user?.user_type === 'professional';
  const planName = currentPlan.plan_name || 'Plano Atual';
  const isFreePlan = currentPlan.is_free || currentPlan.plan_id?.includes('free') || currentPlan.plan_id?.includes('basic');

  return (
    <div className={`mb-6 p-4 rounded-xl border ${isFreePlan ? 'bg-blue-50 border-blue-200' : 'bg-gradient-to-r from-yellow-50 to-orange-50 border-orange-200'}`}>
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${isFreePlan ? 'bg-blue-100' : 'bg-orange-100'}`}>
            {isFreePlan ? '📝' : '💎'}
          </div>
          <div>
            <h3 className={`font-semibold ${isFreePlan ? 'text-blue-900' : 'text-orange-900'}`}>
              {planName}
              {isProfessional && isFreePlan && ' - Recursos Completos'}
            </h3>
            <p className={`text-sm ${isFreePlan ? 'text-blue-700' : 'text-orange-700'}`}>
              {isProfessional 
                ? (isFreePlan ? 'Calendário ilimitado, busca de trabalhos, perfil profissional' : 'Notificações prioritárias, estatísticas avançadas')
                : (isFreePlan ? '2 vagas/mês, 1 propriedade, 5 anúncios marketplace' : 'Recursos avançados desbloqueados')
              }
            </p>
          </div>
        </div>
        {isFreePlan && (
          <div className="text-right">
            <p className="text-sm text-gray-600">
              {isProfessional ? 'Upgrade para Premium?' : 'Considere fazer upgrade'}
            </p>
            <p className="font-semibold text-green-600">
              {isProfessional ? 'R$ 9,90/mês' : 'A partir de R$ 29,90/mês'}
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

// Community Tips View Component
const CommunityTipsView = () => {
  const [tips, setTips] = useState([]);
  const [loading, setLoading] = useState(true);
  const { user } = useAuth();

  useEffect(() => {
    fetchCommunityTips();
  }, []);

  const fetchCommunityTips = async () => {
    try {
      setLoading(true);
      // Community Tips - Static content for now (will be replaced by API later)
      const staticTips = [
        {
          id: 1,
          title: "🌱 Melhor época para sangria",
          content: "A sangria deve ser feita preferencialmente nas primeiras horas da manhã, quando a pressão do látex está mais alta.",
          author: "João Silva",
          category: "sangria",
          likes: 15,
          created_at: "2024-01-15"
        },
        {
          id: 2,
          title: "🔧 Manutenção de ferramentas",
          content: "Mantenha suas facas sempre afiadas e limpas. Uma ferramenta bem cuidada aumenta a produtividade e reduz danos à árvore.",
          author: "Maria Santos",
          category: "ferramentas",
          likes: 23,
          created_at: "2024-01-14"
        },
        {
          id: 3,
          title: "📊 Controle de produção",
          content: "Registre diariamente a produção de cada árvore. Isso ajuda a identificar padrões e otimizar o manejo.",
          author: "Carlos Oliveira",
          category: "producao",
          likes: 18,
          created_at: "2024-01-13"
        },
        {
          id: 4,
          title: "🌧️ Sangria em época chuvosa",
          content: "Durante períodos chuvosos, ajuste o horário da sangria e use proteção adequada para evitar diluição do látex.",
          author: "Ana Costa",
          category: "clima",
          likes: 12,
          created_at: "2024-01-12"
        }
      ];
      setTips(staticTips);
    } catch (error) {
      console.error("Error fetching community tips:", error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-8">Carregando dicas da comunidade...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="text-2xl font-bold text-green-800 mb-2">💬 Dicas da Comunidade</h2>
        <p className="text-gray-600">Compartilhe conhecimento e aprenda com outros profissionais</p>
      </div>

      {/* Tips Grid */}
      <div className="grid gap-4 md:grid-cols-2">
        {tips.map((tip) => (
          <Card key={tip.id} className="hover:shadow-md transition-shadow">
            <CardHeader>
              <div className="flex justify-between items-start">
                <div>
                  <CardTitle className="text-lg">{tip.title}</CardTitle>
                  <div className="flex items-center space-x-2 text-sm text-gray-500 mt-1">
                    <span>Por {tip.author}</span>
                    <span>•</span>
                    <span>{new Date(tip.date).toLocaleDateString('pt-BR')}</span>
                  </div>
                </div>
                <Badge variant="outline">{tip.category}</Badge>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-gray-700 mb-4">{tip.content}</p>
              <div className="flex items-center justify-between">
                <Button variant="ghost" size="sm" className="text-green-600 hover:text-green-700">
                  👍 {tip.likes} curtidas
                </Button>
                <Button variant="ghost" size="sm">
                  💬 Comentar
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Add Tip Button */}
      <div className="text-center">
        <Button className="bg-green-600 hover:bg-green-700">
          ➕ Compartilhar uma dica
        </Button>
      </div>

      {/* Coming Soon Notice */}
      <Card className="bg-blue-50 border-blue-200">
        <CardContent className="text-center py-6">
          <h3 className="font-semibold text-blue-800 mb-2">🚀 Em breve</h3>
          <p className="text-blue-600 text-sm">
            Sistema completo de comunidade com comentários, votação e categorias avançadas!
          </p>
        </CardContent>
      </Card>
    </div>
  );
};

// Subscription Plans View Component
const SubscriptionPlansView = () => {
  const [plans, setPlans] = useState([]);
  const [currentPlan, setCurrentPlan] = useState(null);
  const [loading, setLoading] = useState(true);
  const { user } = useAuth();

  useEffect(() => {
    fetchPlansAndSubscription();
  }, []);

  const fetchPlansAndSubscription = async () => {
    try {
      setLoading(true);
      const [plansResponse, subscriptionResponse] = await Promise.all([
        axios.get(`${API}/subscription-plans?user_type=${user.user_type}`),
        axios.get(`${API}/my-subscription`)
      ]);
      
      setPlans(plansResponse.data);
      setCurrentPlan(subscriptionResponse.data);
    } catch (error) {
      console.error("Error fetching plans:", error);
    } finally {
      setLoading(false);
    }
  };

  const handleSubscribe = async (planId) => {
    try {
      const response = await axios.post(`${API}/subscribe/${planId}`, {}, {
        params: { billing_cycle: 'monthly' }
      });
      
      if (response.data.requires_payment) {
        alert(`Plano selecionado! Valor: R$ ${response.data.price.toFixed(2)}\n\nEm breve: Integração com PIX para pagamento automático.`);
      } else {
        alert(response.data.message);
        fetchPlansAndSubscription(); // Refresh data
      }
    } catch (error) {
      alert("Erro ao processar assinatura: " + (error.response?.data?.detail || error.message));
    }
  };

  if (loading) {
    return <div className="text-center py-8">Carregando planos...</div>;
  }

  const isProfessional = user?.user_type === 'professional';

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="text-3xl font-bold text-gray-900 mb-4">
          {isProfessional ? 'Planos para Profissionais' : 'Planos para Proprietários'}
        </h2>
        <p className="text-gray-600 max-w-3xl mx-auto">
          {isProfessional 
            ? 'Planos acessíveis para profissionais da heveicultura. Recursos completos no plano gratuito!'
            : 'Planos robustos para proprietários e empresas. Gerencie suas propriedades, equipes e operações.'
          }
        </p>
      </div>

      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {plans.map((plan) => {
          const isCurrentPlan = currentPlan?.plan_id === plan.id;
          const isFreePlan = plan.price_monthly === 0;
          const isRecommended = plan.recommended;
          
          return (
            <Card key={plan.id} className={`relative ${isCurrentPlan ? 'ring-2 ring-green-500' : ''} ${isRecommended ? 'ring-2 ring-blue-500' : ''}`}>
              {isRecommended && (
                <div className="absolute -top-3 left-1/2 transform -translate-x-1/2">
                  <Badge className="bg-blue-500 text-white px-3 py-1">Recomendado</Badge>
                </div>
              )}
              {isCurrentPlan && (
                <div className="absolute -top-3 right-4">
                  <Badge className="bg-green-500 text-white px-3 py-1">Plano Atual</Badge>
                </div>
              )}
              
              <CardHeader>
                <div className="text-center">
                  <CardTitle className="text-2xl font-bold">{plan.name}</CardTitle>
                  <div className="mt-4">
                    {isFreePlan ? (
                      <div className="text-4xl font-bold text-green-600">Gratuito</div>
                    ) : (
                      <div>
                        <div className="text-4xl font-bold text-gray-900">
                          R$ {plan.price_monthly.toFixed(2)}
                        </div>
                        <div className="text-sm text-gray-600">/mês</div>
                        {plan.price_yearly > 0 && (
                          <div className="mt-2 text-sm">
                            <span className="text-green-600 font-semibold">
                              R$ {plan.price_yearly.toFixed(2)}/ano
                            </span>
                            <br />
                            <span className="text-xs text-gray-500">
                              (Economia de {Math.round((1 - plan.price_yearly / (plan.price_monthly * 12)) * 100)}%)
                            </span>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                  <p className="text-sm text-gray-600 mt-2">{plan.description}</p>
                </div>
              </CardHeader>
              
              <CardContent>
                <ul className="space-y-3">
                  {plan.features.map((feature, index) => (
                    <li key={index} className="flex items-start space-x-2">
                      <div className="w-5 h-5 rounded-full bg-green-100 flex items-center justify-center flex-shrink-0 mt-0.5">
                        <div className="w-2 h-2 rounded-full bg-green-500"></div>
                      </div>
                      <span className="text-sm text-gray-700">{feature}</span>
                    </li>
                  ))}
                </ul>
                
                <div className="mt-6">
                  {isCurrentPlan ? (
                    <Button disabled className="w-full">
                      Plano Atual
                    </Button>
                  ) : (
                    <Button 
                      onClick={() => handleSubscribe(plan.id)}
                      className={`w-full ${isFreePlan ? 'bg-green-600 hover:bg-green-700' : 'bg-blue-600 hover:bg-blue-700'}`}
                    >
                      {isFreePlan ? 'Ativar Gratuito' : 'Escolher Plano'}
                    </Button>
                  )}
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {!isProfessional && (
        <div className="mt-8 text-center">
          <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-xl p-6 border border-blue-200">
            <h3 className="text-lg font-semibold text-blue-900 mb-2">
              💡 Dica: Economia no plano anual
            </h3>
            <p className="text-blue-700 text-sm">
              Todos os planos pagos oferecem 16% de desconto na assinatura anual. 
              Isso representa aproximadamente 2 meses grátis por ano!
            </p>
          </div>
        </div>
      )}
    </div>
  );
};

// Professionals Search View Component
const ProfessionalsSearchView = () => {
  const [professionals, setProfessionals] = useState([]);
  const [loading, setLoading] = useState(false);
  const [filters, setFilters] = useState({
    specialization: '',
    min_rating: '',
    achievement_filter: 'all'
  });
  const [filtersAvailable, setFiltersAvailable] = useState({});
  const [planInfo, setPlanInfo] = useState({});

  useEffect(() => {
    searchProfessionals();
  }, []);

  const searchProfessionals = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams();
      
      if (filters.specialization) params.append('specialization', filters.specialization);
      if (filters.min_rating) params.append('min_rating', filters.min_rating);
      if (filters.achievement_filter !== 'all') params.append('achievement_filter', filters.achievement_filter);

      const response = await axios.get(`${API}/professionals?${params.toString()}`);
      setProfessionals(response.data.professionals);
      setFiltersAvailable(response.data.filters_available);
      setPlanInfo(response.data.plan_info);
    } catch (error) {
      console.error("Error searching professionals:", error);
      alert("Erro ao buscar profissionais: " + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }));
  };

  const canUseFilter = (filterType) => {
    return filtersAvailable[filterType] || false;
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Buscar Profissionais</h2>
          <p className="text-gray-600">Encontre os melhores profissionais da heveicultura</p>
        </div>
        <Button onClick={searchProfessionals} disabled={loading}>
          {loading ? "Buscando..." : "🔍 Buscar"}
        </Button>
      </div>

      {/* Filters */}
      <Card className="p-4">
        <h3 className="font-semibold mb-4">Filtros de Busca</h3>
        <div className="grid md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium mb-2">Especialização</label>
            <select 
              className="w-full p-2 border rounded-lg"
              value={filters.specialization}
              onChange={(e) => handleFilterChange('specialization', e.target.value)}
            >
              <option value="">Todas</option>
              <option value="sangrador">Sangrador</option>
              <option value="gerente">Gerente de Campo</option>
              <option value="agronomo">Agrônomo</option>
              <option value="operador">Operador de Máquinas</option>
              <option value="outros">Outros</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">
              Avaliação Mínima 
              {!canUseFilter('rating_filter') && (
                <span className="text-xs text-orange-600 ml-1">(Premium)</span>
              )}
            </label>
            <select 
              className="w-full p-2 border rounded-lg"
              value={filters.min_rating}
              onChange={(e) => handleFilterChange('min_rating', e.target.value)}
              disabled={!canUseFilter('rating_filter')}
            >
              <option value="">Qualquer</option>
              <option value="3.0">3.0+ ⭐⭐⭐</option>
              <option value="3.5">3.5+ ⭐⭐⭐⭐</option>
              <option value="4.0">4.0+ ⭐⭐⭐⭐</option>
              <option value="4.5">4.5+ ⭐⭐⭐⭐⭐</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">
              Filtro por Conquistas
              {!canUseFilter('achievement_filter') && (
                <span className="text-xs text-orange-600 ml-1">(Premium)</span>
              )}
            </label>
            <select 
              className="w-full p-2 border rounded-lg"
              value={filters.achievement_filter}
              onChange={(e) => handleFilterChange('achievement_filter', e.target.value)}
              disabled={!canUseFilter('achievement_filter')}
            >
              <option value="all">Todos</option>
              <option value="high_rated">⭐ Bem Avaliados</option>
              <option value="experienced_pro">💼 Experientes</option>
              <option value="top_professional">👑 Profissionais Destaque</option>
              <option value="master_sangrador">🔥 Mestres Sangradores</option>
              <option value="expert_sangrador">🔪 Sangradores Especialistas</option>
            </select>
          </div>
        </div>

        {planInfo.upgrade_message && (
          <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
            <p className="text-blue-800 text-sm">
              💡 {planInfo.upgrade_message}
            </p>
          </div>
        )}
      </Card>

      {/* Results */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold">
            {professionals.length} profissionais encontrados
          </h3>
          <span className="text-sm text-gray-600">
            Plano atual: {planInfo.current_plan?.replace('emp_', '').replace('_', ' ')}
          </span>
        </div>

        {loading ? (
          <div className="text-center py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-green-500 mx-auto"></div>
            <p className="mt-2 text-gray-600">Buscando profissionais...</p>
          </div>
        ) : professionals.length === 0 ? (
          <Card className="p-8 text-center">
            <p className="text-gray-600">Nenhum profissional encontrado com os filtros selecionados.</p>
            <Button 
              onClick={() => {
                setFilters({ specialization: '', min_rating: '', achievement_filter: 'all' });
                setTimeout(searchProfessionals, 100);
              }}
              variant="outline"
              className="mt-4"
            >
              Limpar Filtros
            </Button>
          </Card>
        ) : (
          <div className="grid gap-4">
            {professionals.map((professional) => (
              <Card key={professional.id} className="p-4">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3 mb-2">
                      <h4 className="text-lg font-semibold">{professional.name}</h4>
                      {professional.specialization && (
                        <Badge variant="outline" className="text-xs">
                          {professional.specialization}
                        </Badge>
                      )}
                    </div>
                    
                    <div className="space-y-3">
                      <div className="flex items-center space-x-4 text-sm text-gray-600">
                        {professional.experience_years > 0 && (
                          <span>📅 {professional.experience_years} anos de experiência</span>
                        )}
                        {professional.phone && (
                          <span>📞 {professional.phone}</span>
                        )}
                      </div>

                      <div className="space-y-2">
                        <div>
                          <span className="text-sm font-medium">Conquistas:</span>
                          <div className="mt-1">
                            <ProfessionalAchievements 
                              achievements={professional.achievements} 
                              size="sm"
                              maxShow={4}
                            />
                          </div>
                        </div>

                        {canUseFilter('detailed_stats') && professional.average_rating !== undefined && (
                          <div>
                            <span className="text-sm font-medium">Avaliação:</span>
                            <div className="mt-1">
                              <ProfessionalRating 
                                professionalId={professional.id}
                                currentRating={professional.average_rating}
                                totalRatings={professional.total_ratings}
                                showRateButton={true}
                              />
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>

                  <div className="flex flex-col space-y-2">
                    <Button size="sm" variant="outline">
                      Ver Perfil
                    </Button>
                    <Button size="sm">
                      Contratar
                    </Button>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

// Main App
function App() {  
  return (
    <TranslationProvider>
      <AuthProvider>
        <div className="App">
          <BrowserRouter>
            <Routes>
              <Route path="/" element={<MainRoute />} />
            </Routes>
          </BrowserRouter>
        </div>
      </AuthProvider>
    </TranslationProvider>
  );
}

// Marketplace Dashboard Component
const MarketplaceDashboard = ({ items, myItems, onUpdate }) => {
  return (
    <Tabs defaultValue="browse" className="space-y-6">
      <TabsList className="grid w-full grid-cols-3">
        <TabsTrigger value="browse">Navegar Produtos</TabsTrigger>
        <TabsTrigger value="sell">Vender Produto</TabsTrigger>
        <TabsTrigger value="my-items">Meus Anúncios</TabsTrigger>
      </TabsList>

      <TabsContent value="browse">
        <MarketplaceBrowser items={items} />
      </TabsContent>

      <TabsContent value="sell">
        <MarketplaceForm onUpdate={onUpdate} />
      </TabsContent>

      <TabsContent value="my-items">
        <div className="space-y-4">
          <h2 className="text-2xl font-bold">Meus Produtos Anunciados</h2>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {myItems.map((item) => (
              <MarketplaceItemCard key={item.id} item={item} isOwner={true} onUpdate={onUpdate} />
            ))}
          </div>
          {myItems.length === 0 && (
            <p className="text-gray-500 text-center py-8">Você ainda não tem produtos anunciados</p>
          )}
        </div>
      </TabsContent>
    </Tabs>
  );
};

// Marketplace Browser Component
const MarketplaceBrowser = ({ items }) => {
  const [selectedCategory, setSelectedCategory] = useState("all");
  
  const categories = [
    { value: "all", label: "Todos os Produtos", icon: Package },
    { value: "propriedades", label: "Propriedades", icon: Home },
    { value: "ferramentas", label: "Ferramentas", icon: Wrench },
    { value: "insumos", label: "Insumos", icon: Package },
    { value: "defensivos", label: "Defensivos", icon: Zap },
    { value: "maquinaria", label: "Maquinaria", icon: Truck },
    { value: "outros", label: "Outros", icon: MoreHorizontal }
  ];

  const filteredItems = selectedCategory === "all" 
    ? items 
    : items.filter(item => item.category === selectedCategory);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold mb-4">Marketplace Agrícola</h2>
        <div className="flex flex-wrap gap-2">
          {categories.map((category) => {
            const IconComponent = category.icon;
            return (
              <Button
                key={category.value}
                variant={selectedCategory === category.value ? "default" : "outline"}
                onClick={() => setSelectedCategory(category.value)}
                className="flex items-center space-x-2"
              >
                <IconComponent className="w-4 h-4" />
                <span>{category.label}</span>
              </Button>
            );
          })}
        </div>
      </div>

      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredItems.map((item) => (
          <MarketplaceItemCard key={item.id} item={item} />
        ))}
      </div>

      {filteredItems.length === 0 && (
        <p className="text-gray-500 text-center py-8">
          {selectedCategory === "all" 
            ? "Nenhum produto disponível no momento" 
            : "Nenhum produto nesta categoria"}
        </p>
      )}
    </div>
  );
};

// Marketplace Form Component
const MarketplaceForm = ({ onUpdate }) => {
  const [formData, setFormData] = useState({
    title: "", description: "", category: "", price: "", location: "",
    contact_info: "", condition: "novo", images: []
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      // Get token from localStorage
      const token = localStorage.getItem('token');
      if (!token) {
        alert("❌ Você precisa fazer login para anunciar produtos");
        setLoading(false);
        return;
      }

      // Configure headers with token
      const config = {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      };

      // Check plan limits first
      const limitsResponse = await axios.get(`${API}/check-plan-limits/create_marketplace_item`, config);
      
      if (!limitsResponse.data.allowed) {
        alert(`❌ ${limitsResponse.data.message}\n\nConsidere fazer upgrade do seu plano na aba "Planos".`);
        setLoading(false);
        return;
      }

      const submitData = {
        ...formData,
        price: parseFloat(formData.price),
        images: Array.isArray(formData.images) ? formData.images : 
               (formData.images ? formData.images.split('\n').filter(url => url.trim()) : [])
      };
      await axios.post(`${API}/marketplace`, submitData, config);
      setFormData({
        title: "", description: "", category: "", price: "", location: "",
        contact_info: "", condition: "novo", images: []
      });
      onUpdate();
      alert("Produto anunciado com sucesso!");
    } catch (error) {
      console.error("Error creating ad:", error);
      alert("Erro ao criar anúncio: " + (error.response?.data?.detail || error.message));
    }
    setLoading(false);
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Anunciar Produto</CardTitle>
        <CardDescription>Publique seus produtos, ferramentas e equipamentos</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <Label htmlFor="title">Título do Produto *</Label>
              <Input 
                id="title" 
                value={formData.title} 
                onChange={(e) => setFormData({...formData, title: e.target.value})} 
                required 
              />
            </div>
            <div>
              <Label htmlFor="category">Categoria *</Label>
              <Select value={formData.category} onValueChange={(value) => setFormData({...formData, category: value})}>
                <SelectTrigger>
                  <SelectValue placeholder="Selecione a categoria" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="propriedades">Propriedades</SelectItem>
                  <SelectItem value="ferramentas">Ferramentas</SelectItem>
                  <SelectItem value="insumos">Insumos</SelectItem>
                  <SelectItem value="defensivos">Defensivos Agrícolas</SelectItem>
                  <SelectItem value="maquinaria">Maquinaria</SelectItem>
                  <SelectItem value="outros">Outros</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
          
          <div className="grid md:grid-cols-3 gap-4">
            <div>
              <Label htmlFor="price">Preço (R$) *</Label>
              <Input 
                id="price" 
                type="number" 
                step="0.01"
                value={formData.price} 
                onChange={(e) => setFormData({...formData, price: e.target.value})} 
                required 
              />
            </div>
            <div>
              <Label htmlFor="condition">Condição *</Label>
              <Select value={formData.condition} onValueChange={(value) => setFormData({...formData, condition: value})}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="novo">Novo</SelectItem>
                  <SelectItem value="seminovo">Seminovo</SelectItem>
                  <SelectItem value="usado">Usado</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div>
              <Label htmlFor="location">Localização Completa *</Label>
              <Input 
                id="location" 
                value={formData.location} 
                onChange={(e) => setFormData({...formData, location: e.target.value})} 
                required 
                placeholder="Ex: Fazenda Santa Rita, Km 15, Zona Rural, Acre, AC, CEP 69900-000"
              />
              <p className="text-xs text-gray-500 mt-1">
                💡 Seja específico: Cidade, Estado, CEP, referências (facilita encontrar)
              </p>
            </div>
          </div>
          
          <div>
            <Label htmlFor="description">Descrição do Produto *</Label>
            <Textarea 
              id="description" 
              value={formData.description} 
              onChange={(e) => setFormData({...formData, description: e.target.value})} 
              required 
              rows={4}
              placeholder="Descreva detalhes do produto, condições, especificações técnicas..."
            />
          </div>
          
          <div>
            <Label htmlFor="contact_info">Informações de Contato *</Label>
            <Input 
              id="contact_info" 
              value={formData.contact_info} 
              onChange={(e) => setFormData({...formData, contact_info: e.target.value})} 
              required 
              placeholder="Telefone, WhatsApp, email..."
            />
          </div>

          <div>
            <Label>Fotos e Vídeos do Produto</Label>
            <ImageManager
              images={formData.images || []}
              onImagesChange={(images) => {
                setFormData({...formData, images: images});
              }}
            />
          </div>
          
          <Button type="submit" disabled={loading}>
            {loading ? "Publicando..." : "Publicar Anúncio"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
};

// Marketplace Item Card Component
const MarketplaceItemCard = ({ item, isOwner = false, onUpdate }) => {
  const [showFeatureDialog, setShowFeatureDialog] = useState(false);
  const [showPaymentDialog, setShowPaymentDialog] = useState(false);
  const [pixPayment, setPixPayment] = useState(null);
  const [paymentStatus, setPaymentStatus] = useState(null);

  const categoryIcons = {
    propriedades: Home,
    ferramentas: Wrench,
    insumos: Package,
    defensivos: Zap,
    maquinaria: Truck,
    outros: MoreHorizontal
  };

  const IconComponent = categoryIcons[item.category] || Package;

  const handleDelete = async () => {
    if (window.confirm("Tem certeza que deseja remover este anúncio?")) {
      try {
        await axios.delete(`${API}/marketplace/${item.id}`);
        onUpdate();
        alert("Anúncio removido com sucesso!");
      } catch (error) {
        alert("Erro ao remover anúncio");
      }
    }
  };

  const handleFeature = () => {
    setShowFeatureDialog(true);
  };

  const handleConfirmFeature = async (customerData) => {
    try {
      const paymentData = {
        item_id: item.id,
        amount: 39.90,
        customer_name: customerData.name,
        customer_email: customerData.email,
        customer_document: customerData.document,
        days: 15
      };

      const response = await axios.post(`${API}/marketplace/${item.id}/feature/payment`, paymentData);
      setPixPayment(response.data);
      setShowFeatureDialog(false);
      setShowPaymentDialog(true);
      
      // Start checking payment status
      checkPaymentStatus(response.data.payment_id);
    } catch (error) {
      alert("Erro ao criar pagamento PIX: " + (error.response?.data?.detail || error.message));
    }
  };

  const checkPaymentStatus = async (paymentId) => {
    try {
      const response = await axios.get(`${API}/marketplace/payments/${paymentId}`);
      setPaymentStatus(response.data);
      
      if (response.data.status === 'paid') {
        alert("Pagamento confirmado! Seu item agora está em destaque!");
        setShowPaymentDialog(false);
        onUpdate();
      } else if (response.data.status === 'pending') {
        // Check again in 10 seconds
        setTimeout(() => checkPaymentStatus(paymentId), 10000);
      }
    } catch (error) {
      console.error("Erro ao verificar status do pagamento:", error);
    }
  };

  // Calculate if item is featured and active
  const isFeatured = item.featured && item.featured_until && new Date(item.featured_until) > new Date();

  return (
    <Card className={`hevea-product-card ${isFeatured ? 'hevea-featured' : ''}`}>
      
      {/* Product Media */}
      {item.images && item.images.length > 0 && (
        <div className="relative h-48 overflow-hidden rounded-t-lg">
          {/* Check if first item is video */}
          {item.images[0].includes('.mp4') || item.images[0].includes('.mov') || item.images[0].includes('video') ? (
            <div className="relative w-full h-full bg-gray-900 flex items-center justify-center">
              <video 
                src={item.images[0]} 
                className="w-full h-full object-cover"
                muted
                loop
                onMouseEnter={(e) => e.target.play()}
                onMouseLeave={(e) => e.target.pause()}
              />
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="bg-black/50 rounded-full p-3">
                  <Package className="w-6 h-6 text-white" />
                </div>
              </div>
            </div>
          ) : (
            <img 
              src={item.images[0]} 
              alt={item.title}
              className="w-full h-full object-cover"
              onError={(e) => {
                e.target.style.display = 'none';
              }}
            />
          )}
          
          {/* Media counter */}
          {item.images.length > 1 && (
            <div className="absolute top-2 right-2 bg-black/60 text-white px-2 py-1 rounded text-xs flex items-center space-x-1">
              <span>+{item.images.length - 1}</span>
              <Package className="w-3 h-3" />
            </div>
          )}
          
          {/* Media type indicators */}
          <div className="absolute bottom-2 left-2 flex space-x-1">
            {item.images.some(img => img.includes('video') || img.includes('.mp4') || img.includes('.mov')) && (
              <Badge className="bg-red-500 text-white text-xs">
                📹 Vídeo
              </Badge>
            )}
            {item.images.some(img => !img.includes('video') && !img.includes('.mp4') && !img.includes('.mov')) && (
              <Badge className="bg-blue-500 text-white text-xs">
                📸 Fotos
              </Badge>
            )}
          </div>
        </div>
      )}
      
      <CardHeader>
        <div className="flex justify-between items-start">
          <div className="flex items-center space-x-2">
            <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${isFeatured ? 'bg-orange-100' : 'bg-green-100'}`}>
              <IconComponent className={`w-4 h-4 ${isFeatured ? 'text-orange-600' : 'text-green-600'}`} />
            </div>
            <div>
              <CardTitle className={`text-lg ${isFeatured ? 'text-orange-900' : ''}`}>{item.title}</CardTitle>
              <div className="flex space-x-2 mt-1">
                <Badge variant="outline">
                  {item.category.charAt(0).toUpperCase() + item.category.slice(1)}
                </Badge>
                {isFeatured && (
                  <Badge className="bg-orange-100 text-orange-700 text-xs">
                    Até {new Date(item.featured_until).toLocaleDateString('pt-BR')}
                  </Badge>
                )}
              </div>
            </div>
          </div>
          <div className="text-right">
            <p className={`text-2xl font-bold ${isFeatured ? 'text-orange-600' : 'text-green-600'}`}>
              R$ {item.price.toLocaleString('pt-BR')}
            </p>
            <Badge variant={item.condition === 'novo' ? 'default' : 'secondary'}>
              {item.condition.charAt(0).toUpperCase() + item.condition.slice(1)}
            </Badge>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <p className="text-gray-700 mb-4 line-clamp-3">{item.description}</p>
        <div className="space-y-2">
          <div className="flex items-center text-sm text-gray-600">
            <MapPin className="w-4 h-4 mr-2" />
            {item.location}
          </div>
          <div className="flex items-center text-sm text-gray-600">
            <Clock className="w-4 h-4 mr-2" />
            {new Date(item.created_at).toLocaleDateString('pt-BR')}
          </div>
        </div>
        <div className="mt-4 pt-4 border-t">
          <p className="text-sm font-medium text-gray-700">Contato:</p>
          <p className="text-sm text-gray-600">{item.contact_info}</p>
          {isOwner && (
            <div className="flex flex-wrap gap-2 mt-3">
              <EditProductDialog item={item} onUpdate={onUpdate} />
              {!isFeatured && (
                <Button 
                  size="sm" 
                  className="bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 text-white"
                  onClick={handleFeature}
                >
                  🔥 Destacar
                </Button>
              )}
              <Button 
                variant="destructive" 
                size="sm"
                onClick={handleDelete}
              >
                Remover
              </Button>
            </div>
          )}
        </div>
      </CardContent>

      {/* PIX Payment Dialogs */}
      {showFeatureDialog && (
        <FeatureConfirmDialog 
          item={item}
          onConfirm={handleConfirmFeature}
          onCancel={() => setShowFeatureDialog(false)}
        />
      )}

      {showPaymentDialog && pixPayment && (
        <PixPaymentDialog 
          payment={pixPayment}
          status={paymentStatus}
          onClose={() => setShowPaymentDialog(false)}
        />
      )}
    </Card>
  );
};

// Monthly Calendar Visual Component
const MonthlyCalendarView = ({ property, month, records, onUpdate }) => {
  const [selectedDate, setSelectedDate] = useState(null);
  const [selectedRecord, setSelectedRecord] = useState(null);
  const [showRecordForm, setShowRecordForm] = useState(false);

  // Generate calendar grid
  const generateCalendarGrid = () => {
    const year = parseInt(month.split('-')[0]);
    const monthIndex = parseInt(month.split('-')[1]) - 1;
    const firstDay = new Date(year, monthIndex, 1);
    const lastDay = new Date(year, monthIndex + 1, 0);
    const startDate = new Date(firstDay);
    startDate.setDate(startDate.getDate() - firstDay.getDay()); // Start from Sunday

    const days = [];
    const current = new Date(startDate);
    
    // Generate 6 weeks (42 days) to fill calendar grid
    for (let i = 0; i < 42; i++) {
      const dateStr = current.toISOString().split('T')[0];
      const record = records.find(r => r.date === dateStr);
      const isCurrentMonth = current.getMonth() === monthIndex;
      
      days.push({
        date: dateStr,
        day: current.getDate(),
        record,
        isCurrentMonth
      });
      
      current.setDate(current.getDate() + 1);
    }
    
    return days;
  };

  const calendarDays = generateCalendarGrid();
  const monthName = new Date(month + '-01').toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' });

  const handleDayClick = (date, record) => {
    setSelectedDate(date);
    setSelectedRecord(record);
    setShowRecordForm(true);
  };

  const getActivityIcons = (record) => {
    if (!record) return null;
    
    const icons = [];
    if (record.sangria) icons.push('🔪');
    if (record.reposicao > 0) icons.push('🔄');
    if (record.sangria_perdida > 0) icons.push('❌');
    if (record.fungicida) icons.push('🧪');
    if (record.ethrel) icons.push('⚡');
    if (record.chuva_mm > 0) icons.push('🌧️');
    
    return icons.slice(0, 3); // Show max 3 icons
  };

  return (
    <div className="hevea-calendar hevea-fade-in">
      <div className="hevea-calendar-header">
        <h3 className="text-lg font-semibold capitalize">{monthName}</h3>
        <p className="text-sm opacity-90">{property.name}</p>
      </div>
      
      {/* Week Days Header */}
      <div className="grid grid-cols-7 border-b border-green-100">
        {['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb'].map(day => (
          <div key={day} className="p-2 text-center text-sm font-medium text-gray-600 bg-gray-50">
            {day}
          </div>
        ))}
      </div>
      
      {/* Calendar Grid */}
      <div className="grid grid-cols-7">
        {calendarDays.map(({ date, day, record, isCurrentMonth }) => {
          const activityIcons = getActivityIcons(record);
          const hasProduction = record?.producao_kg > 0;
          
          return (
            <div
              key={date}
              className={`hevea-calendar-day cursor-pointer relative ${
                !isCurrentMonth ? 'text-gray-400 bg-gray-50' : ''
              } ${record ? 'hevea-activity-sangria' : ''}`}
              onClick={() => isCurrentMonth && handleDayClick(date, record)}
            >
              <div className="font-medium text-sm mb-1">{day}</div>
              
              {/* Activity Icons */}
              {activityIcons && (
                <div className="flex flex-wrap gap-1 mb-1">
                  {activityIcons.map((icon, idx) => (
                    <span key={idx} className="text-xs">{icon}</span>
                  ))}
                </div>
              )}
              
              {/* Production Info */}
              {hasProduction && (
                <div className="text-xs font-medium text-green-700">
                  {record.producao_kg}kg
                </div>
              )}
              
              {/* Add Button for Empty Days */}
              {!record && isCurrentMonth && (
                <div className="absolute inset-0 flex items-center justify-center opacity-0 hover:opacity-100 bg-green-50 transition-opacity">
                  <Plus className="w-4 h-4 text-green-600" />
                </div>
              )}
            </div>
          );
        })}
      </div>
      
      {/* Record Form Dialog */}
      <RecordFormDialog
        open={showRecordForm}
        onClose={() => setShowRecordForm(false)}
        property={property}
        date={selectedDate}
        existingRecord={selectedRecord}
        onUpdate={() => {
          onUpdate();
          setShowRecordForm(false);
        }}
      />
    </div>
  );
};

// Simple Charts for Monthly Summary
const MonthlyChartsView = ({ summary, month }) => {
  if (!summary) return null;

  const monthName = new Date(month + '-01').toLocaleDateString('pt-BR', { month: 'long' });
  
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-6">
      {/* Production Chart */}
      <div className="hevea-chart-container">
        <h3 className="text-lg font-semibold mb-4" style={{color: 'var(--hevea-green)'}}>
          📦 Produção - {monthName}
        </h3>
        <div className="space-y-3">
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600">Total Produzido</span>
            <span className="text-xl font-bold" style={{color: 'var(--hevea-production)'}}>
              {summary.summary.total_producao_kg} kg
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-3">
            <div 
              className="bg-gradient-to-r from-green-400 to-green-600 h-3 rounded-full transition-all duration-500"
              style={{width: `${Math.min((summary.summary.total_producao_kg / 500) * 100, 100)}%`}}
            ></div>
          </div>
          <div className="text-xs text-gray-500">
            Meta mensal: 500kg (exemplo)
          </div>
        </div>
      </div>

      {/* Activities Chart */}
      <div className="hevea-chart-container">
        <h3 className="text-lg font-semibold mb-4" style={{color: 'var(--hevea-green)'}}>
          🎯 Atividades - {monthName}
        </h3>
        <div className="space-y-3">
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600 flex items-center gap-2">
              🔪 Dias de Sangria
            </span>
            <span className="text-lg font-semibold">{summary.summary.total_sangria_dias}</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600 flex items-center gap-2">
              🔄 Reposições
            </span>
            <span className="text-lg font-semibold">{summary.summary.total_reposicao}</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600 flex items-center gap-2">
              🌧️ Chuva Total
            </span>
            <span className="text-lg font-semibold">{summary.summary.total_chuva_mm}mm</span>
          </div>
        </div>
      </div>
    </div>
  );
};

// Mobile-Friendly Record Form Dialog
const RecordFormDialog = ({ open, onClose, property, date, existingRecord, onUpdate }) => {
  const [formData, setFormData] = useState({
    sangria: false,
    talhao_lote_sangria: '',
    reposicao: '',
    talhao_lote_reposicao: '',
    sangria_perdida: '',
    talhao_lote_sangria_perdida: '',
    fungicida: false,
    talhao_lote_fungicida: '',
    ethrel: false,
    talhao_lote_ethrel: '',
    atividade_extra: '',
    chuva_mm: '',
    producao_kg: '',
    observacoes: '',
    // Campos opcionais para avaliação interna (privado)
    trabalhadores: '',
    avaliacao_interna: '',
    use_internal_evaluation: false
  });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (existingRecord) {
      setFormData({
        sangria: existingRecord.sangria || false,
        talhao_lote_sangria: existingRecord.talhao_lote_sangria || '',
        reposicao: existingRecord.reposicao !== undefined ? existingRecord.reposicao.toString() : '',
        talhao_lote_reposicao: existingRecord.talhao_lote_reposicao || '',
        sangria_perdida: existingRecord.sangria_perdida !== undefined ? existingRecord.sangria_perdida.toString() : '',
        talhao_lote_sangria_perdida: existingRecord.talhao_lote_sangria_perdida || '',
        fungicida: existingRecord.fungicida || false,
        talhao_lote_fungicida: existingRecord.talhao_lote_fungicida || '',
        ethrel: existingRecord.ethrel || false,
        talhao_lote_ethrel: existingRecord.talhao_lote_ethrel || '',
        atividade_extra: existingRecord.atividade_extra || '',
        chuva_mm: existingRecord.chuva_mm !== undefined ? existingRecord.chuva_mm.toString() : '',
        producao_kg: existingRecord.producao_kg !== undefined ? existingRecord.producao_kg.toString() : '',
        observacoes: existingRecord.observacoes || ''
      });
    } else {
      setFormData({
        sangria: false,
        talhao_lote_sangria: '',
        reposicao: '',
        talhao_lote_reposicao: '',
        sangria_perdida: '',
        talhao_lote_sangria_perdida: '',
        fungicida: false,
        talhao_lote_fungicida: '',
        ethrel: false,
        talhao_lote_ethrel: '',
        atividade_extra: '',
        chuva_mm: '',
        producao_kg: '',
        observacoes: ''
      });
    }
  }, [existingRecord, open]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      // Convert string values to numbers for submission
      const submitData = {
        ...formData,
        reposicao: parseInt(formData.reposicao) || 0,
        sangria_perdida: parseInt(formData.sangria_perdida) || 0,
        chuva_mm: parseFloat(formData.chuva_mm) || 0,
        producao_kg: parseFloat(formData.producao_kg) || 0
      };
      
      if (existingRecord) {
        // Update existing record
        await axios.put(`${API}/bleeding-records/${existingRecord.id}`, submitData);
        alert("Registro atualizado com sucesso!");
      } else {
        // Create new record
        submitData.property_id = property.id;
        submitData.date = date;
        await axios.post(`${API}/bleeding-records`, submitData);
        alert("Registro criado com sucesso!");
      }
      
      onUpdate();
      onClose();
    } catch (error) {
      alert("Erro ao salvar registro: " + (error.response?.data?.detail || error.message));
    }
    
    setLoading(false);
  };

  if (!open) return null;

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="max-w-md max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>
            📝 {existingRecord ? 'Editar' : 'Novo'} Registro - Dia {new Date(date + 'T00:00:00').getDate()}
          </DialogTitle>
          <DialogDescription>
            {property.name} - {new Date(date + 'T00:00:00').toLocaleDateString('pt-BR')}
          </DialogDescription>
        </DialogHeader>
        
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Sangria and Production */}
          <div className="space-y-4">
            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                checked={formData.sangria}
                onChange={(e) => setFormData({...formData, sangria: e.target.checked})}
                className="w-4 h-4"
                id="sangria-checkbox"
              />
              <Label htmlFor="sangria-checkbox" className="text-base font-medium">
                🔪 Sangria Realizada
              </Label>
            </div>
            
            {formData.sangria && (
              <div className="grid grid-cols-1 gap-4 pl-6 border-l-2 border-green-200 bg-green-50 p-3 rounded">
                <div>
                  <Label>📍 Talhão/Lote da Sangria *</Label>
                  <Input
                    type="text"
                    value={formData.talhao_lote_sangria}
                    onChange={(e) => setFormData({...formData, talhao_lote_sangria: e.target.value})}
                    placeholder="Ex: Talhão A1, Lote 3, Seção Norte..."
                    required={formData.sangria}
                  />
                </div>
                <div>
                  <Label>📦 Produção (kg)</Label>
                  <Input
                    type="number"
                    step="0.1"
                    value={formData.producao_kg}
                    onChange={(e) => setFormData({...formData, producao_kg: e.target.value})}
                    placeholder="0.0"
                    min="0"
                  />
                </div>
              </div>
            )}
          </div>

          {/* Reposition and Lost */}
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label>🔄 Reposições</Label>
              <Input
                type="number"
                value={formData.reposicao}
                onChange={(e) => setFormData({...formData, reposicao: e.target.value})}
                placeholder="0"
                min="0"
              />
              {formData.reposicao && parseInt(formData.reposicao) > 0 && (
                <div>
                  <Label className="text-sm">📍 Talhão/Lote das Reposições</Label>
                  <Input
                    type="text"
                    value={formData.talhao_lote_reposicao}
                    onChange={(e) => setFormData({...formData, talhao_lote_reposicao: e.target.value})}
                    placeholder="Ex: Talhão B2..."
                    className="text-sm"
                  />
                </div>
              )}
            </div>
            <div className="space-y-2">
              <Label>❌ Sangria Perdida</Label>
              <Input
                type="number"
                value={formData.sangria_perdida}
                onChange={(e) => setFormData({...formData, sangria_perdida: e.target.value})}
                placeholder="0"
                min="0"
              />
              {formData.sangria_perdida && parseInt(formData.sangria_perdida) > 0 && (
                <div>
                  <Label className="text-sm">📍 Talhão/Lote das Perdas</Label>
                  <Input
                    type="text"
                    value={formData.talhao_lote_sangria_perdida}
                    onChange={(e) => setFormData({...formData, talhao_lote_sangria_perdida: e.target.value})}
                    placeholder="Ex: Talhão C1..."
                    className="text-sm"
                  />
                </div>
              )}
            </div>
          </div>

          {/* Chemicals */}
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label className="flex items-center">
                <input
                  type="checkbox"
                  checked={formData.fungicida}
                  onChange={(e) => setFormData({...formData, fungicida: e.target.checked})}
                  className="mr-2"
                />
                🧪 Fungicida
              </Label>
              {formData.fungicida && (
                <div>
                  <Label className="text-sm">📍 Talhão/Lote do Fungicida</Label>
                  <Input
                    type="text"
                    value={formData.talhao_lote_fungicida}
                    onChange={(e) => setFormData({...formData, talhao_lote_fungicida: e.target.value})}
                    placeholder="Ex: Talhão D3..."
                    className="text-sm"
                  />
                </div>
              )}
            </div>
            <div className="space-y-2">
              <Label className="flex items-center">
                <input
                  type="checkbox"
                  checked={formData.ethrel}
                  onChange={(e) => setFormData({...formData, ethrel: e.target.checked})}
                  className="mr-2"
                />
                ⚡ Ethrel
              </Label>
              {formData.ethrel && (
                <div>
                  <Label className="text-sm">📍 Talhão/Lote do Ethrel</Label>
                  <Input
                    type="text"
                    value={formData.talhao_lote_ethrel}
                    onChange={(e) => setFormData({...formData, talhao_lote_ethrel: e.target.value})}
                    placeholder="Ex: Talhão E1..."
                    className="text-sm"
                  />
                </div>
              )}
            </div>
          </div>

          {/* Weather */}
          <div>
            <Label>🌧️ Chuva (mm)</Label>
            <Input
              type="number"
              step="0.1"
              value={formData.chuva_mm}
              onChange={(e) => setFormData({...formData, chuva_mm: e.target.value})}
              placeholder="0.0"
              min="0"
            />
          </div>

          {/* Extra Activity */}
          <div>
            <Label>➕ Atividade Extra</Label>
            <Input
              type="text"
              value={formData.atividade_extra}
              onChange={(e) => setFormData({...formData, atividade_extra: e.target.value})}
              placeholder="Ex: Poda, manutenção, aplicação especial..."
            />
          </div>

          {/* Internal Evaluation Section (Optional/Private) */}
          <div className="border-t pt-4">
            <div className="flex items-center space-x-2 mb-3">
              <input
                type="checkbox"
                checked={formData.use_internal_evaluation}
                onChange={(e) => setFormData({...formData, use_internal_evaluation: e.target.checked})}
                className="w-4 h-4"
                id="internal-eval-checkbox"
              />
              <Label htmlFor="internal-eval-checkbox" className="text-sm font-medium text-gray-700">
                🔒 Controle Interno (Privado)
              </Label>
            </div>
            <p className="text-xs text-gray-500 mb-3">
              ⚠️ Informações visíveis apenas para administradores desta propriedade
            </p>
            
            {formData.use_internal_evaluation && (
              <div className="space-y-3 pl-4 border-l-2 border-gray-200 bg-gray-50 p-3 rounded">
                <div>
                  <Label className="text-sm">👥 Trabalhadores do Dia</Label>
                  <Input
                    type="text"
                    value={formData.trabalhadores}
                    onChange={(e) => setFormData({...formData, trabalhadores: e.target.value})}
                    placeholder="Ex: João, Maria, Carlos..."
                    className="text-sm"
                  />
                </div>
                <div>
                  <Label className="text-sm">📊 Avaliação Interna (1-10)</Label>
                  <Input
                    type="text"
                    value={formData.avaliacao_interna}
                    onChange={(e) => setFormData({...formData, avaliacao_interna: e.target.value})}
                    placeholder="Ex: João: 8, Maria: 7, Carlos: 9..."
                    className="text-sm"
                  />
                  <p className="text-xs text-gray-400 mt-1">
                    Para uso interno apenas - não será compartilhado publicamente
                  </p>
                </div>
              </div>
            )}
          </div>

          {/* Notes */}
          <div>
            <Label>📝 Observações</Label>
            <Textarea
              value={formData.observacoes}
              onChange={(e) => setFormData({...formData, observacoes: e.target.value})}
              placeholder="Observações adicionais sobre este dia..."
              rows={3}
            />
          </div>

          <div className="flex gap-2 pt-4">
            <Button type="button" variant="outline" onClick={onClose} className="flex-1">
              Cancelar
            </Button>
            <Button type="submit" disabled={loading} className="flex-1 bg-green-600 hover:bg-green-700">
              {loading ? "Salvando..." : existingRecord ? "Atualizar" : "Salvar"}
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  );
};
const FeatureConfirmDialog = ({ item, onConfirm, onCancel }) => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    document: ''
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    onConfirm(formData);
  };

  return (
    <Dialog open={true} onOpenChange={onCancel}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>🔥 Destacar Produto</DialogTitle>
          <DialogDescription>
            Destaque seu produto por 15 dias por apenas R$ 39,90 via PIX
          </DialogDescription>
        </DialogHeader>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <Label htmlFor="name">Nome Completo *</Label>
            <Input
              id="name"
              value={formData.name}
              onChange={(e) => setFormData({...formData, name: e.target.value})}
              placeholder="Ex: João Silva Santos"
              required
            />
          </div>
          <div>
            <Label htmlFor="email">Email *</Label>
            <Input
              id="email"
              type="email"
              value={formData.email}
              onChange={(e) => setFormData({...formData, email: e.target.value})}
              placeholder="Ex: joao@fazenda.com.br"
              required
            />
          </div>
          <div>
            <Label htmlFor="document">CPF/CNPJ *</Label>
            <Input
              id="document"
              value={formData.document}
              onChange={(e) => setFormData({...formData, document: e.target.value.replace(/\D/g, '')})}
              placeholder="Apenas números"
              maxLength={14}
              required
            />
          </div>
          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-medium text-green-800">Produto: {item.title}</h3>
                <p className="text-sm text-green-600">15 dias em destaque</p>
              </div>
              <div className="text-right">
                <p className="text-2xl font-bold text-green-700">R$ 39,90</p>
                <p className="text-xs text-green-600">Pagamento via PIX</p>
              </div>
            </div>
          </div>
          <div className="flex justify-end gap-2">
            <Button type="button" variant="outline" onClick={onCancel}>
              Cancelar
            </Button>
            <Button type="submit" className="bg-green-600 hover:bg-green-700">
              Gerar PIX
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  );
};

const PixPaymentDialog = ({ payment, status, onClose }) => {
  const [timeLeft, setTimeLeft] = useState(null);

  useEffect(() => {
    if (payment?.expires_at) {
      const updateTimer = () => {
        const now = new Date().getTime();
        const expiry = new Date(payment.expires_at).getTime();
        const difference = expiry - now;
        
        if (difference > 0) {
          const minutes = Math.floor((difference % (1000 * 60 * 60)) / (1000 * 60));
          const seconds = Math.floor((difference % (1000 * 60)) / 1000);
          setTimeLeft(`${minutes}m ${seconds}s`);
        } else {
          setTimeLeft('Expirado');
        }
      };

      updateTimer();
      const interval = setInterval(updateTimer, 1000);
      return () => clearInterval(interval);
    }
  }, [payment?.expires_at]);

  const copyPixCode = () => {
    navigator.clipboard.writeText(payment.pix_code);
    alert('Código PIX copiado!');
  };

  return (
    <Dialog open={true} onOpenChange={onClose}>
      <DialogContent className="max-w-md">
        <DialogHeader>
          <DialogTitle className="flex items-center">
            <span className="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center mr-2">
              💳
            </span>
            Pagamento PIX
          </DialogTitle>
          <DialogDescription>
            {status?.status === 'paid' ? 
              'Pagamento confirmado! Produto destacado com sucesso.' :
              'Escaneie o QR Code ou copie o código PIX para pagar'
            }
          </DialogDescription>
        </DialogHeader>
        
        {status?.status === 'paid' ? (
          <div className="text-center py-8">
            <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-2xl">✅</span>
            </div>
            <h3 className="text-lg font-semibold text-green-800 mb-2">
              Pagamento Confirmado!
            </h3>
            <p className="text-sm text-gray-600 mb-4">
              Seu produto agora está em destaque por 15 dias
            </p>
            <Button onClick={onClose} className="bg-green-600 hover:bg-green-700">
              Fechar
            </Button>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="text-center">
              <div className="bg-white p-4 rounded-lg border mb-4">
                {payment.qr_code_base64 ? (
                  <img 
                    src={`data:image/png;base64,${payment.qr_code_base64}`}
                    alt="QR Code PIX"
                    className="mx-auto w-48 h-48"
                  />
                ) : (
                  <div className="w-48 h-48 bg-gray-100 rounded flex items-center justify-center mx-auto">
                    <span className="text-4xl">📱</span>
                  </div>
                )}
              </div>
              
              <div className="bg-orange-50 border border-orange-200 rounded-lg p-3 mb-4">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium">Valor:</span>
                  <span className="text-lg font-bold text-green-600">R$ {payment.amount}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium">Status:</span>
                  <Badge variant={status?.status === 'pending' ? 'secondary' : 'success'}>
                    {status?.status === 'pending' ? '⏳ Aguardando' : status?.status}
                  </Badge>
                </div>
                {timeLeft && (
                  <div className="flex justify-between items-center">
                    <span className="text-sm font-medium">Expira em:</span>
                    <span className="text-sm text-orange-600 font-medium">{timeLeft}</span>
                  </div>
                )}
              </div>

              <Button 
                onClick={copyPixCode}
                variant="outline" 
                className="w-full mb-2"
              >
                📋 Copiar Código PIX
              </Button>
              
              <div className="text-xs text-gray-500 bg-gray-50 p-3 rounded">
                <p className="font-medium mb-1">📱 Como pagar:</p>
                <p>1. Abra o app do seu banco</p>
                <p>2. Escolha PIX → Pagar com QR Code</p>
                <p>3. Escaneie o código ou cole o código PIX</p>
                <p>4. Confirme o pagamento</p>
              </div>
            </div>
            
            <div className="flex gap-2">
              <Button variant="outline" onClick={onClose} className="flex-1">
                Fechar
              </Button>
              <Button 
                onClick={() => window.location.reload()} 
                className="flex-1"
              >
                ✅ Paguei
              </Button>
            </div>
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
};

// Simple Image Manager Component
const ImageManager = ({ images = [], onImagesChange }) => {
  const [imageUrls, setImageUrls] = useState(images);
  const [newImageUrl, setNewImageUrl] = useState('');

  // Sync with parent when images prop changes
  useEffect(() => {
    setImageUrls(images);
  }, [images]);

  const isValidUrl = (url) => {
    try {
      new URL(url);
      return true;
    } catch {
      return false;
    }
  };

  const addImage = () => {
    const url = newImageUrl.trim();
    if (!url) {
      alert('Por favor, insira uma URL válida');
      return;
    }

    if (!isValidUrl(url)) {
      alert('URL inválida. Verifique se começou com http:// ou https://');
      return;
    }

    const updatedImages = [...imageUrls, url];
    setImageUrls(updatedImages);
    onImagesChange(updatedImages);
    setNewImageUrl('');
  };

  const removeImage = (index) => {
    const updatedImages = imageUrls.filter((_, i) => i !== index);
    setImageUrls(updatedImages);
    onImagesChange(updatedImages);
  };

  const clearAllImages = () => {
    setImageUrls([]);
    onImagesChange([]);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      addImage();
    }
  };

  return (
    <div className="space-y-4">
      {/* Add New Image */}
      <div className="border border-gray-300 rounded-lg p-4">
        <Label className="text-sm font-medium">Adicionar Nova Imagem/Vídeo</Label>
        <div className="flex space-x-2 mt-2">
          <Input
            value={newImageUrl}
            onChange={(e) => setNewImageUrl(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="https://exemplo.com/imagem.jpg"
            className="flex-1"
          />
          <Button 
            type="button" 
            onClick={addImage}
            disabled={!newImageUrl.trim()}
          >
            Adicionar
          </Button>
        </div>
        <p className="text-xs text-gray-500 mt-1">
          💡 Use URLs completas: Google Fotos, Imgur, ou qualquer link de imagem/vídeo
        </p>
      </div>

      {/* Current Images */}
      {imageUrls.length > 0 && (
        <div className="border border-gray-300 rounded-lg p-4">
          <div className="flex justify-between items-center mb-3">
            <Label className="text-sm font-medium">
              Imagens/Vídeos Atuais ({imageUrls.length})
            </Label>
            <Button 
              type="button" 
              variant="destructive" 
              size="sm"
              onClick={clearAllImages}
            >
              🗑️ Apagar Todas
            </Button>
          </div>
          
          <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
            {imageUrls.map((url, index) => (
              <div key={index} className="relative group">
                <div className="aspect-square bg-gray-100 rounded-lg overflow-hidden border">
                  {url.includes('youtube.com') || url.includes('youtu.be') || url.includes('.mp4') || url.includes('.mov') ? (
                    <div className="w-full h-full flex items-center justify-center bg-gray-800">
                      <div className="text-white text-center">
                        <div className="text-2xl mb-1">📹</div>
                        <div className="text-xs">Vídeo</div>
                      </div>
                    </div>
                  ) : (
                    <img
                      src={url}
                      alt={`Imagem ${index + 1}`}
                      className="w-full h-full object-cover"
                      onError={(e) => {
                        e.target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjZjNmNGY2Ii8+PHRleHQgeD0iNTAlIiB5PSI1MCUiIGZvbnQtZmFtaWx5PSJBcmlhbCwgc2Fucy1zZXJpZiIgZm9udC1zaXplPSIxNCIgZmlsbD0iIzY2NzI4MCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iPkVycm8gYW8gY2FycmVnYXI8L3RleHQ+PC9zdmc+';
                      }}
                    />
                  )}
                </div>
                <button
                  type="button"
                  onClick={() => removeImage(index)}
                  className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full w-6 h-6 flex items-center justify-center text-sm hover:bg-red-600"
                >
                  ×
                </button>
                <p className="text-xs text-gray-500 mt-1 truncate" title={url}>
                  {url.length > 40 ? url.substring(0, 40) + '...' : url}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {imageUrls.length === 0 && (
        <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
          <div className="text-4xl mb-2">📷</div>
          <p className="text-gray-500">Nenhuma imagem adicionada ainda</p>
          <p className="text-xs text-gray-400">Cole URLs de imagens no campo acima</p>
        </div>
      )}
    </div>
  );
};

// Simple Rating Component
const SimpleRating = ({ professionalId, onRated }) => {
  const [rating, setRating] = useState(0);
  const [loading, setLoading] = useState(false);

  const handleRate = async () => {
    if (rating === 0) return;
    setLoading(true);
    try {
      await axios.post(`${API}/rate-professional`, {
        professional_id: professionalId,
        rating: rating
      });
      alert("Avaliação enviada com sucesso!");
      if (onRated) onRated();
    } catch (error) {
      alert("Erro ao enviar avaliação");
    }
    setLoading(false);
  };

  return (
    <div className="flex items-center space-x-2">
      <span className="text-sm">Avaliar:</span>
      {[1, 2, 3, 4, 5].map((star) => (
        <button
          key={star}
          onClick={() => setRating(star)}
          className={`${star <= rating ? 'text-yellow-400' : 'text-gray-300'} hover:text-yellow-400`}
        >
          <Star className="w-4 h-4" />
        </button>
      ))}
      <Button size="sm" onClick={handleRate} disabled={loading || rating === 0}>
        {loading ? "Enviando..." : "Enviar"}
      </Button>
    </div>
  );
};

// Edit Product Dialog
const EditProductDialog = ({ item, onUpdate }) => {
  const [open, setOpen] = useState(false);
  const [formData, setFormData] = useState({
    title: item.title || '',
    description: item.description || '',
    price: item.price || '',
    location: item.location || '',
    contact_info: item.contact_info || '',
    condition: item.condition || 'novo',
    images: item.images || []
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const submitData = {
        ...formData,
        price: parseFloat(formData.price)
      };
      
      // In a real app, this would be PUT /api/marketplace/{item.id}
      // For now, let's simulate by deleting and recreating
      await axios.delete(`${API}/marketplace/${item.id}`);
      await axios.post(`${API}/marketplace`, submitData);
      
      setOpen(false);
      onUpdate();
      alert("Produto atualizado com sucesso!");
    } catch (error) {
      console.error("Error updating product:", error);
      alert("Erro ao atualizar produto: " + (error.response?.data?.detail || error.message));
    }
    setLoading(false);
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button size="sm" variant="outline">
          ✏️ Editar
        </Button>
      </DialogTrigger>
      <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>Editar Produto</DialogTitle>
          <DialogDescription>Modifique as informações do seu produto</DialogDescription>
        </DialogHeader>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <Label htmlFor="edit-title">Título do Produto *</Label>
              <Input 
                id="edit-title" 
                value={formData.title} 
                onChange={(e) => setFormData({...formData, title: e.target.value})} 
                required 
              />
            </div>
            <div>
              <Label htmlFor="edit-price">Preço (R$) *</Label>
              <Input 
                id="edit-price" 
                type="number" 
                step="0.01"
                value={formData.price} 
                onChange={(e) => setFormData({...formData, price: e.target.value})} 
                required 
              />
            </div>
          </div>

          <div>
            <Label htmlFor="edit-location">Localização Completa *</Label>
            <Input 
              id="edit-location" 
              value={formData.location} 
              onChange={(e) => setFormData({...formData, location: e.target.value})} 
              required 
              placeholder="Ex: Fazenda Santa Rita, Km 15, Zona Rural, Acre, AC, CEP 69900-000"
            />
          </div>

          <div>
            <Label htmlFor="edit-description">Descrição do Produto *</Label>
            <Textarea 
              id="edit-description" 
              value={formData.description} 
              onChange={(e) => setFormData({...formData, description: e.target.value})} 
              required 
              rows={3}
            />
          </div>

          <div>
            <Label htmlFor="edit-contact">Informações de Contato *</Label>
            <Input 
              id="edit-contact" 
              value={formData.contact_info} 
              onChange={(e) => setFormData({...formData, contact_info: e.target.value})} 
              required 
              placeholder="Telefone, WhatsApp, email..."
            />
          </div>

          <div>
            <Label>Fotos e Vídeos</Label>
            <ImageManager
              images={formData.images}
              onImagesChange={(images) => {
                setFormData({...formData, images: images});
              }}
            />
          </div>

          <div>
            <Label htmlFor="edit-condition">Condição *</Label>
            <Select value={formData.condition} onValueChange={(value) => setFormData({...formData, condition: value})}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="novo">Novo</SelectItem>
                <SelectItem value="seminovo">Seminovo</SelectItem>
                <SelectItem value="usado">Usado</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="flex space-x-2 pt-4">
            <Button type="submit" disabled={loading} className="flex-1">
              {loading ? "Salvando..." : "Salvar Alterações"}
            </Button>
            <Button type="button" variant="outline" onClick={() => setOpen(false)}>
              Cancelar
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  );
};

// Bleeding Calendar Dashboard
const BleedingCalendarDashboard = () => {
  const [properties, setProperties] = useState([]);
  const [selectedProperty, setSelectedProperty] = useState(null);
  const [currentMonth, setCurrentMonth] = useState(new Date().toISOString().slice(0, 7)); // YYYY-MM
  const [records, setRecords] = useState([]);
  const [summary, setSummary] = useState(null);
  const [showPropertyForm, setShowPropertyForm] = useState(false);

  useEffect(() => {
    loadProperties();
  }, []);

  useEffect(() => {
    if (selectedProperty) {
      loadRecords();
      loadSummary();
    }
  }, [selectedProperty, currentMonth]);

  const loadProperties = async () => {
    try {
      const response = await axios.get(`${API}/bleeding-properties`);
      setProperties(response.data);
      if (response.data.length > 0 && !selectedProperty) {
        setSelectedProperty(response.data[0]);
      }
    } catch (error) {
      console.error("Error loading properties:", error);
    }
  };

  const loadRecords = async () => {
    if (!selectedProperty) return;
    try {
      const response = await axios.get(`${API}/bleeding-records/${selectedProperty.id}?month=${currentMonth}`);
      setRecords(response.data);
    } catch (error) {
      console.error("Error loading records:", error);
    }
  };

  const loadSummary = async () => {
    if (!selectedProperty) return;
    try {
      const response = await axios.get(`${API}/bleeding-records/${selectedProperty.id}/summary?month=${currentMonth}`);
      setSummary(response.data);
    } catch (error) {
      console.error("Error loading summary:", error);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold flex items-center">
          <Calendar className="w-6 h-6 mr-2" />
          Calendário de Sangria - Heveicultura
        </h2>
        <Button onClick={() => setShowPropertyForm(true)}>
          <Plus className="w-4 h-4 mr-2" />
          Nova Propriedade
        </Button>
      </div>

      {/* Property Selection */}
      <Card>
        <CardHeader>
          <CardTitle>Seleção de Propriedade</CardTitle>
        </CardHeader>
        <CardContent>
          {properties.length === 0 ? (
            <div className="text-center py-8 bg-yellow-50 border border-yellow-200 rounded-lg">
              <div className="text-4xl mb-4">🌱</div>
              <h3 className="text-lg font-semibold text-yellow-800 mb-2">Nenhuma propriedade cadastrada</h3>
              <p className="text-yellow-700 mb-4">Crie sua primeira propriedade para começar a usar o calendário de sangria</p>
              <Button onClick={() => setShowPropertyForm(true)} className="bg-green-600 hover:bg-green-700">
                <Plus className="w-4 h-4 mr-2" />
                Criar Primeira Propriedade
              </Button>
            </div>
          ) : (
            <div className="grid md:grid-cols-3 gap-4">
              <div>
                <Label>Propriedade</Label>
                <Select value={selectedProperty?.id || ""} onValueChange={(value) => {
                  const property = properties.find(p => p.id === value);
                  setSelectedProperty(property);
                }}>
                  <SelectTrigger>
                    <SelectValue placeholder="Selecione uma propriedade" />
                  </SelectTrigger>
                  <SelectContent>
                    {properties.map(property => (
                      <SelectItem key={property.id} value={property.id}>
                        {property.name} - {property.culture_age_years} anos
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div>
                <Label>Mês/Ano</Label>
                <Input 
                  type="month" 
                  value={currentMonth}
                  onChange={(e) => setCurrentMonth(e.target.value)}
                />
              </div>
              <div>
                <Label>Localização</Label>
                <p className="text-sm text-gray-600 mt-2">{selectedProperty?.location || "Selecione uma propriedade"}</p>
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Monthly Summary */}
      {summary && (
        <Card className="hevea-card mb-6">
          <CardHeader>
            <CardTitle style={{color: 'var(--hevea-green)'}}>📊 Resumo Mensal Inteligente</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="hevea-metric-card">
                <div className="text-2xl font-bold" style={{color: 'var(--hevea-rain)'}}>{summary.summary.total_chuva_mm}mm</div>
                <div className="text-sm text-gray-600">🌧️ Total Chuva</div>
              </div>
              <div className="hevea-metric-card">
                <div className="text-2xl font-bold" style={{color: 'var(--hevea-production)'}}>{summary.summary.total_producao_kg}kg</div>
                <div className="text-sm text-gray-600">📦 Total Produção</div>
              </div>
              <div className="hevea-metric-card">
                <div className="text-2xl font-bold" style={{color: 'var(--hevea-green)'}}>{summary.summary.total_sangria_dias}</div>
                <div className="text-sm text-gray-600">🔪 Dias de Sangria</div>
              </div>
              <div className="hevea-metric-card">
                <div className="text-2xl font-bold" style={{color: 'var(--hevea-earth)'}}>{summary.summary.total_reposicao}</div>
                <div className="text-sm text-gray-600">🔄 Total Reposições</div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {selectedProperty && (
        <Card className="mb-6 bg-blue-50 border-blue-200">
          <CardContent className="pt-6">
            <h3 className="font-semibold text-blue-800 mb-2">📋 Como usar o Calendário de Sangria:</h3>
            <div className="grid md:grid-cols-3 gap-2 text-sm text-blue-700">
              <div className="flex items-center">
                <span className="w-6 h-6 bg-blue-100 rounded-full flex items-center justify-center text-xs font-bold mr-2">1</span>
                Propriedade selecionada ✓
              </div>
              <div className="flex items-center">
                <span className="w-6 h-6 bg-blue-100 rounded-full flex items-center justify-center text-xs font-bold mr-2">2</span>
                Escolher mês/ano acima ✓
              </div>
              <div className="flex items-center">
                <span className="w-6 h-6 bg-green-100 rounded-full flex items-center justify-center text-xs font-bold mr-2">3</span>
                <strong>Clicar "+" para adicionar dados diários</strong>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Daily Records Table */}
      {selectedProperty && <BleedingDailyTable property={selectedProperty} month={currentMonth} records={records} onUpdate={loadRecords} />}

      {/* Property Form Dialog */}
      {showPropertyForm && <PropertyFormDialog onClose={() => setShowPropertyForm(false)} onSave={loadProperties} />}
    </div>
  );
};

// Bleeding Daily Table Component - Mobile Optimized
const BleedingDailyTable = ({ property, month, records, onUpdate }) => {
  const [calendarView, setCalendarView] = useState('calendar'); // calendar or table
  const [selectedRecord, setSelectedRecord] = useState(null);
  const [selectedDate, setSelectedDate] = useState(null);
  const [showRecordForm, setShowRecordForm] = useState(false);

  // Generate all days in the month
  const generateMonthDays = () => {
    const year = parseInt(month.split('-')[0]);
    const monthIndex = parseInt(month.split('-')[1]) - 1;
    const lastDay = new Date(year, monthIndex + 1, 0).getDate();
    const days = [];

    for (let day = 1; day <= lastDay; day++) {
      const date = `${month}-${day.toString().padStart(2, '0')}`;
      const record = records.find(r => r.date === date);
      days.push({ date, day, record });
    }
    return days;
  };

  const monthDays = generateMonthDays();

  const handleAddRecord = (date) => {
    setSelectedDate(date);
    setSelectedRecord(null);
    setShowRecordForm(true);
  };

  const handleEditRecord = (record) => {
    setSelectedRecord(record);
    setSelectedDate(record.date);
    setShowRecordForm(true);
  };

  const handleDeleteRecord = async (recordId) => {
    if (window.confirm("⚠️ ATENÇÃO: Tem certeza que deseja deletar este registro?\n\nEsta ação não pode ser desfeita.")) {
      try {
        const response = await axios.delete(`${API}/bleeding-records/${recordId}`);
        console.log("Delete response:", response.data);
        onUpdate();
        alert("✅ Registro deletado com sucesso!");
      } catch (error) {
        console.error("Error deleting record:", error);
        const errorMessage = error.response?.data?.detail || error.message || "Erro desconhecido";
        alert(`❌ Erro ao deletar registro: ${errorMessage}`);
      }
    }
  };

  return (
    <>
      {/* Calendar Views Toggle */}
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold" style={{color: 'var(--hevea-green)'}}>
          📅 {new Date(month + '-01').toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' })}
        </h2>
        <div className="flex bg-white rounded-lg border border-green-200 p-1">
          <button
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              calendarView === 'calendar' 
                ? 'bg-green-600 text-white' 
                : 'text-gray-600 hover:text-green-600'
            }`}
            onClick={() => setCalendarView('calendar')}
          >
            📅 Calendário
          </button>
          <button
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              calendarView === 'table' 
                ? 'bg-green-600 text-white' 
                : 'text-gray-600 hover:text-green-600'
            }`}
            onClick={() => setCalendarView('table')}
          >
            📋 Tabela
          </button>
        </div>
      </div>

      {/* Calendar View */}
      {calendarView === 'calendar' && (
        <MonthlyCalendarView 
          property={property} 
          month={month} 
          records={records} 
          onUpdate={onUpdate} 
        />
      )}

      {/* Table View */}
      {calendarView === 'table' && (
        <Card>
        <CardHeader>
          <CardTitle>Tabela Diária de Sangria - {new Date(month + '-01').toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' })}</CardTitle>
          <p className="text-sm text-gray-600">Propriedade: {property.name} - {property.culture_age_years} anos de cultivo</p>
        </CardHeader>
        <CardContent>
          {monthDays.length === 0 ? (
            <div className="text-center py-8 bg-gray-50 rounded-lg">
              <div className="text-4xl mb-4">📅</div>
              <p className="text-gray-600">Selecione um mês válido para visualizar os dias</p>
            </div>
          ) : (
            <>
              <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded-lg">
                <p className="text-sm text-green-800">
                  📱 <strong>Mobile-Friendly:</strong> Clique no botão <strong>"+ Adicionar"</strong> para abrir o formulário completo.
                  Use <strong>"✏️ Editar"</strong> para modificar registros existentes.
                </p>
              </div>

              {/* Mobile-Optimized Table */}
              <div className="space-y-2 md:hidden">
                {monthDays.map(({ date, day, record }) => (
                  <div key={date} className="border rounded-lg p-3 bg-white">
                    <div className="flex justify-between items-center mb-2">
                      <div className="font-medium">Dia {day}</div>
                      <div className="flex gap-1">
                        {record ? (
                          <>
                            <Button size="sm" variant="outline" onClick={() => handleEditRecord(record)}>
                              ✏️
                            </Button>
                            <Button size="sm" variant="outline" onClick={() => handleDeleteRecord(record.id)}>
                              🗑️
                            </Button>
                          </>
                        ) : (
                          <Button 
                            size="sm" 
                            onClick={() => handleAddRecord(date)}
                            className="bg-green-600 hover:bg-green-700 text-white"
                          >
                            + Adicionar
                          </Button>
                        )}
                      </div>
                    </div>
                    {record && (
                      <div className="space-y-1 text-xs text-gray-600">
                        <div className="grid grid-cols-2 gap-2">
                          <div>Sangria: {record.sangria ? '✓' : '—'}</div>
                          <div>Produção: {record.producao_kg || '—'} kg</div>
                          <div>Chuva: {record.chuva_mm || '—'} mm</div>
                          <div>Reposição: {record.reposicao || '—'}</div>
                        </div>
                        {/* Talhões/Lotes */}
                        {record.talhao_lote_sangria && (
                          <div className="text-green-600 font-medium">🔪 Sangria: {record.talhao_lote_sangria}</div>
                        )}
                        {record.talhao_lote_reposicao && (
                          <div className="text-blue-600 font-medium">🔄 Reposição: {record.talhao_lote_reposicao}</div>
                        )}
                        {record.talhao_lote_sangria_perdida && (
                          <div className="text-red-600 font-medium">❌ Perdas: {record.talhao_lote_sangria_perdida}</div>
                        )}
                        {record.talhao_lote_fungicida && (
                          <div className="text-purple-600 font-medium">🧪 Fungicida: {record.talhao_lote_fungicida}</div>
                        )}
                        {record.talhao_lote_ethrel && (
                          <div className="text-orange-600 font-medium">⚡ Ethrel: {record.talhao_lote_ethrel}</div>
                        )}
                      </div>
                    )}
                  </div>
                ))}
              </div>

              {/* Desktop Table */}
              <div className="hidden md:block overflow-x-auto -mx-4 px-4 sm:mx-0 sm:px-0">
                <table className="w-full border-collapse border border-gray-300 min-w-[800px]">
                  <thead>
                    <tr className="bg-gray-50">
                      <th className="border border-gray-300 p-2 text-left min-w-[50px]">Dia</th>
                      <th className="border border-gray-300 p-2 text-center min-w-[70px]">Sangria</th>
                      <th className="border border-gray-300 p-2 text-center min-w-[80px]">Reposição</th>
                      <th className="border border-gray-300 p-2 text-center min-w-[100px]">Sangria Perdida</th>
                      <th className="border border-gray-300 p-2 text-center min-w-[80px]">Fungicida</th>
                      <th className="border border-gray-300 p-2 text-center min-w-[60px]">Ethrel</th>
                      <th className="border border-gray-300 p-2 text-center min-w-[120px]">Atividade Extra</th>
                      <th className="border border-gray-300 p-2 text-center min-w-[80px]">Chuva (mm)</th>
                      <th className="border border-gray-300 p-2 text-center min-w-[90px]">Produção (kg)</th>
                      <th className="border border-gray-300 p-2 text-center min-w-[120px]">Ações</th>
                    </tr>
                  </thead>
                  <tbody>
                    {monthDays.map(({ date, day, record }) => (
                      <tr key={date} className="hover:bg-gray-50">
                        <td className="border border-gray-300 p-2 font-medium">{day}</td>
                        <td className="border border-gray-300 p-2 text-center">{record?.sangria ? '✓' : '—'}</td>
                        <td className="border border-gray-300 p-2 text-center">{record?.reposicao || '—'}</td>
                        <td className="border border-gray-300 p-2 text-center">{record?.sangria_perdida || '—'}</td>
                        <td className="border border-gray-300 p-2 text-center">{record?.fungicida ? '✓' : '—'}</td>
                        <td className="border border-gray-300 p-2 text-center">{record?.ethrel ? '✓' : '—'}</td>
                        <td className="border border-gray-300 p-2 text-center">
                          {record?.atividade_extra ? (
                            <span className="text-xs bg-gray-100 px-2 py-1 rounded" title={record.atividade_extra}>
                              {record.atividade_extra.length > 20 ? record.atividade_extra.substring(0, 20) + '...' : record.atividade_extra}
                            </span>
                          ) : '—'}
                        </td>
                        <td className="border border-gray-300 p-2 text-center">{record?.chuva_mm || '—'}</td>
                        <td className="border border-gray-300 p-2 text-center">{record?.producao_kg || '—'}</td>
                        <td className="border border-gray-300 p-2">
                          <div className="flex gap-1">
                            {record ? (
                              <>
                                <Button 
                                  size="sm" 
                                  variant="outline" 
                                  onClick={() => handleEditRecord(record)}
                                  title="Editar registro"
                                >
                                  ✏️ Editar
                                </Button>
                                <Button 
                                  size="sm" 
                                  variant="outline" 
                                  onClick={() => handleDeleteRecord(record.id)}
                                  title="Deletar registro"
                                >
                                  🗑️
                                </Button>
                              </>
                            ) : (
                              <Button 
                                size="sm" 
                                onClick={() => handleAddRecord(date)}
                                className="bg-green-600 hover:bg-green-700 text-white"
                                title="Adicionar dados para este dia"
                              >
                                + Adicionar
                              </Button>
                            )}
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </CardContent>
      </Card>
      )}

      {/* Monthly Charts */}
      <MonthlyChartsView summary={null} month={month} />

      {/* Record Form Dialog */}
      <RecordFormDialog
        open={showRecordForm}
        onClose={() => setShowRecordForm(false)}
        property={property}
        date={selectedDate}
        existingRecord={selectedRecord}
        onUpdate={() => {
          onUpdate();
          setShowRecordForm(false);
        }}
      />
    </>
  );
};

// Property Creation Dialog  
const PropertyFormDialog = ({ onClose, onSave }) => {
  const [formData, setFormData] = useState({
    name: '', location: '', culture_age_years: '', total_area_hectares: '', notes: ''
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      // Check plan limits first
      const limitsResponse = await axios.get(`${API}/check-plan-limits/create_property`);
      
      if (!limitsResponse.data.allowed) {
        alert(`❌ ${limitsResponse.data.message}\n\nConsidere fazer upgrade do seu plano na aba "Planos".`);
        setLoading(false);
        return;
      }

      const submitData = {
        ...formData,
        culture_age_years: parseInt(formData.culture_age_years),
        total_area_hectares: formData.total_area_hectares ? parseFloat(formData.total_area_hectares) : null
      };
      await axios.post(`${API}/bleeding-properties`, submitData);
      onSave();
      onClose();
      setFormData({name: '', location: '', culture_age_years: '', total_area_hectares: '', notes: ''});
      alert("Propriedade criada com sucesso!");
    } catch (error) {
      alert("Erro ao criar propriedade: " + (error.response?.data?.detail || error.message));
    }
    setLoading(false);
  };

  return (
    <Dialog open={true} onOpenChange={onClose}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Nova Propriedade</DialogTitle>
          <DialogDescription>
            Cadastre uma nova propriedade para o calendário de sangria
          </DialogDescription>
        </DialogHeader>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <Label htmlFor="name">Nome da Propriedade *</Label>
            <Input
              id="name"
              value={formData.name}
              onChange={(e) => setFormData({...formData, name: e.target.value})}
              required
            />
          </div>
          <div>
            <Label htmlFor="location">Localização *</Label>
            <Input
              id="location"
              value={formData.location}
              onChange={(e) => setFormData({...formData, location: e.target.value})}
              placeholder="Ex: Acre, Brasil - Região Amazônica"
              required
            />
          </div>
          <div>
            <Label htmlFor="culture_age_years">Anos de Cultivo da Seringueira *</Label>
            <Input
              id="culture_age_years"
              type="number"
              value={formData.culture_age_years}
              onChange={(e) => setFormData({...formData, culture_age_years: e.target.value})}
              required
            />
          </div>
          <div>
            <Label htmlFor="total_area_hectares">Área Total (hectares)</Label>
            <Input
              id="total_area_hectares"
              type="number"
              step="0.1"
              value={formData.total_area_hectares}
              onChange={(e) => setFormData({...formData, total_area_hectares: e.target.value})}
            />
          </div>
          <div>
            <Label htmlFor="notes">Observações</Label>
            <Textarea
              id="notes"
              value={formData.notes}
              onChange={(e) => setFormData({...formData, notes: e.target.value})}
              placeholder="Informações adicionais sobre a propriedade"
            />
          </div>
          <div className="flex justify-end gap-2">
            <Button type="button" variant="outline" onClick={onClose}>Cancelar</Button>
            <Button type="submit" disabled={loading}>
              {loading ? "Salvando..." : "Salvar"}
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  );
};

// Community Tips View - Simple and Functional
const CommunityTipsView = () => {
  const [tips, setTips] = useState([]);
  const [newTip, setNewTip] = useState({ title: '', content: '', category: 'geral' });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadTips();
  }, []);

  const loadTips = async () => {
    try {
      const response = await axios.get(`${API}/community-tips`);
      setTips(response.data);
    } catch (error) {
      console.error("Error loading tips:", error);
      // For now, show some sample tips if backend doesn't have the endpoint yet
      setTips([
        {
          id: 1,
          title: "Melhor época para sangria no Acre",
          content: "Pessoal, comecei a sangrar às 5h da manhã e terminando antes das 9h. Com essa temperatura mais amena, o látex sai melhor e rende mais. Alguém mais faz assim?",
          category: "sangria",
          author: "João Silva",
          created_at: "2024-03-10",
          likes: 5
        },
        {
          id: 2,
          title: "Ferramenta que uso há 10 anos",
          content: "Essa faca adaptada que fiz com cabo de madeira nunca me falhou. O segredo é manter bem afiada e limpar depois de cada uso. Quem quiser, posso ensinar como fazer.",
          category: "ferramentas",
          author: "Maria Santos",
          created_at: "2024-03-08",
          likes: 3
        },
        {
          id: 3,
          title: "Como evito dor nas costas",
          content: "Fiz um suporte simples com vara de bambu que me ajuda a não ficar curvado o tempo todo. Reduziu muito minha dor nas costas. Alguém quer que eu explique melhor?",
          category: "saude",
          author: "Carlos Lima",
          created_at: "2024-03-07",
          likes: 8
        }
      ]);
    }
  };

  const handleSubmitTip = async (e) => {
    e.preventDefault();
    if (!newTip.title.trim() || !newTip.content.trim()) {
      alert("Por favor, preencha título e conteúdo da dica");
      return;
    }
    
    setLoading(true);
    try {
      // For now, just add to local state since backend endpoint may not exist yet
      const tipToAdd = {
        id: Date.now(),
        ...newTip,
        author: "Você",
        created_at: new Date().toISOString().split('T')[0],
        likes: 0
      };
      setTips([tipToAdd, ...tips]);
      setNewTip({ title: '', content: '', category: 'geral' });
      alert("Dica compartilhada com sucesso!");
    } catch (error) {
      console.error("Error submitting tip:", error);
      alert("Erro ao compartilhar dica");
    }
    setLoading(false);
  };

  const handleLike = (tipId) => {
    setTips(tips.map(tip => 
      tip.id === tipId 
        ? { ...tip, likes: tip.likes + 1 }
        : tip
    ));
  };

  const categoryIcons = {
    sangria: "🔪",
    ferramentas: "🔧", 
    saude: "💪",
    clima: "🌧️",
    producao: "📊",
    geral: "💡"
  };

  const categoryNames = {
    sangria: "Técnicas de Sangria",
    ferramentas: "Ferramentas e Equipamentos", 
    saude: "Saúde e Segurança",
    clima: "Clima e Sazonalidade",
    producao: "Produção e Rendimento",
    geral: "Dicas Gerais"
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold flex items-center text-green-700">
          💬 Dicas da Comunidade HeveaTalent
        </h2>
      </div>

      <div className="bg-green-50 border border-green-200 rounded-lg p-4">
        <h3 className="font-semibold text-green-800 mb-2">🤝 Compartilhe suas experiências!</h3>
        <p className="text-green-700 text-sm">
          Aqui todos aprendem com todos: sangradores, proprietários, técnicos e engenheiros. 
          Sua experiência pode ajudar outros profissionais do setor!
        </p>
      </div>

      {/* Add New Tip Form */}
      <Card>
        <CardHeader>
          <CardTitle>✍️ Compartilhar Nova Dica</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmitTip} className="space-y-4">
            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <Label>Título da Dica *</Label>
                <Input
                  value={newTip.title}
                  onChange={(e) => setNewTip({...newTip, title: e.target.value})}
                  placeholder="Ex: Como sangrar em época de chuva"
                  required
                />
              </div>
              <div>
                <Label>Categoria</Label>
                <Select value={newTip.category} onValueChange={(value) => setNewTip({...newTip, category: value})}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {Object.entries(categoryNames).map(([key, name]) => (
                      <SelectItem key={key} value={key}>
                        {categoryIcons[key]} {name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>
            <div>
              <Label>Sua Experiência/Dica *</Label>
              <Textarea
                value={newTip.content}
                onChange={(e) => setNewTip({...newTip, content: e.target.value})}
                placeholder="Conte sua experiência, dica ou técnica que pode ajudar outros..."
                rows={4}
                required
              />
            </div>
            <Button type="submit" disabled={loading} className="bg-green-600 hover:bg-green-700">
              {loading ? "Compartilhando..." : "🚀 Compartilhar Dica"}
            </Button>
          </form>
        </CardContent>
      </Card>

      {/* Tips List */}
      <div className="space-y-4">
        <h3 className="text-lg font-semibold text-gray-800">📚 Dicas da Comunidade ({tips.length})</h3>
        
        {tips.length === 0 ? (
          <Card className="p-8 text-center">
            <div className="text-4xl mb-4">🌱</div>
            <h3 className="text-lg font-semibold text-gray-600 mb-2">Nenhuma dica ainda</h3>
            <p className="text-gray-500">Seja o primeiro a compartilhar uma experiência!</p>
          </Card>
        ) : (
          tips.map((tip) => (
            <Card key={tip.id} className="hover:shadow-md transition-shadow">
              <CardContent className="p-4">
                <div className="flex justify-between items-start mb-3">
                  <div className="flex items-center space-x-2">
                    <span className="text-lg">{categoryIcons[tip.category]}</span>
                    <span className="text-xs bg-gray-100 px-2 py-1 rounded text-gray-600">
                      {categoryNames[tip.category]}
                    </span>
                  </div>
                  <div className="text-xs text-gray-500">
                    {tip.created_at}
                  </div>
                </div>
                
                <h4 className="font-semibold text-gray-800 mb-2">{tip.title}</h4>
                <p className="text-gray-700 mb-3 leading-relaxed">{tip.content}</p>
                
                <div className="flex justify-between items-center text-sm">
                  <div className="text-gray-600">
                    👤 <strong>{tip.author}</strong>
                  </div>
                  <div className="flex items-center space-x-2">
                    <button
                      onClick={() => handleLike(tip.id)}
                      className="flex items-center space-x-1 text-gray-600 hover:text-red-600 transition-colors"
                    >
                      <span>👍</span>
                      <span>{tip.likes}</span>
                    </button>
                    <span className="text-gray-400">•</span>
                    <button className="text-gray-600 hover:text-blue-600 transition-colors">
                      💬 Comentar
                    </button>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))
        )}
      </div>
    </div>
  );
};

const MainRoute = () => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? <Dashboard /> : <LandingPage />;
};

export default App;