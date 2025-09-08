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
// Achievement Badge Component - Simple and Positive
const AchievementBadge = ({ type = "active", className = "" }) => {
  return (
    <Badge className={`bg-green-100 text-green-700 border border-green-200 ${className}`}>
      <Star className="w-3 h-3 mr-1" />
      Profissional Ativo
    </Badge>
  );
};

// Achievement List Component
const AchievementsList = ({ achievements = [] }) => {
  const defaultAchievements = [
    { icon: "📝", text: "Perfil Completo" },
    { icon: "🤝", text: "Bem-vindo à Plataforma" }
  ];

  const allAchievements = achievements.length > 0 ? achievements : defaultAchievements;

  return (
    <div className="flex flex-wrap gap-2">
      {allAchievements.map((achievement, index) => (
        <div key={index} className="flex items-center bg-blue-50 text-blue-700 px-2 py-1 rounded-full text-xs">
          <span className="mr-1">{achievement.icon}</span>
          {achievement.text}
        </div>
      ))}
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
          
          <div className="grid md:grid-cols-3 gap-6 max-w-6xl mx-auto mb-12">
            <Card className="bg-white/60 backdrop-blur-sm border-green-200 hover:shadow-lg transition-all duration-300">
              <CardHeader>
                <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center mb-4">
                  <Briefcase className="w-6 h-6 text-blue-600" />
                </div>
                <CardTitle className="text-green-800">{t('jobCenter')}</CardTitle>
                <CardDescription>
                  {t('publishJobs')}
                </CardDescription>
              </CardHeader>
            </Card>
            
            <Card className="bg-white/60 backdrop-blur-sm border-green-200 hover:shadow-lg transition-all duration-300">
              <CardHeader>
                <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center mb-4">
                  <Users className="w-6 h-6 text-green-600" />
                </div>
                <CardTitle className="text-green-800">{t('certifiedProfessionals')}</CardTitle>
                <CardDescription>
                  {t('offerServices')}
                </CardDescription>
              </CardHeader>
            </Card>

            <Card className="bg-white/60 backdrop-blur-sm border-green-200 hover:shadow-lg transition-all duration-300">
              <CardHeader>
                <div className="w-12 h-12 bg-orange-100 rounded-lg flex items-center justify-center mb-4">
                  <ShoppingCart className="w-6 h-6 text-orange-600" />
                </div>
                <CardTitle className="text-green-800">{t('agriculturalMarketplace')}</CardTitle>
                <CardDescription>
                  {t('buyAndSell')}
                </CardDescription>
              </CardHeader>
            </Card>
          </div>

          {/* Hero Images */}
          <div className="grid md:grid-cols-3 gap-6 max-w-5xl mx-auto">
            <div className="relative overflow-hidden rounded-xl shadow-lg h-64">
              <img 
                src="https://images.unsplash.com/photo-1679321750826-34c10afa2b7d?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzV8MHwxfHNlYXJjaHwxfHxydWJiZXIlMjBwbGFudGF0aW9ufGVufDB8fHx8MTc1NzI4OTc2MXww&ixlib=rb-4.1.0&q=85" 
                alt="Coleta de látex" 
                className="w-full h-full object-cover"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent"></div>
              <div className="absolute bottom-4 left-4 text-white">
                <h3 className="font-semibold">Coleta Especializada</h3>
              </div>
            </div>
            <div className="relative overflow-hidden rounded-xl shadow-lg h-64">
              <img 
                src="https://images.unsplash.com/photo-1679321750278-1606c0d1ec9e?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzV8MHwxfHNlYXJjaHwzfHxydWJiZXIlMjBwbGFudGF0aW9ufGVufDB8fHx8MTc1NzI4OTc2MXww&ixlib=rb-4.1.0&q=85" 
                alt="Profissionais trabalhando" 
                className="w-full h-full object-cover"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent"></div>
              <div className="absolute bottom-4 left-4 text-white">
                <h3 className="font-semibold">Equipe Qualificada</h3>
              </div>
            </div>
            <div className="relative overflow-hidden rounded-xl shadow-lg h-64">
              <img 
                src="https://images.pexels.com/photos/9450008/pexels-photo-9450008.jpeg" 
                alt="Coleta de látex com gestão profissional" 
                className="w-full h-full object-cover"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent"></div>
              <div className="absolute bottom-4 left-4 text-white">
                <h3 className="font-semibold">Gestão Profissional</h3>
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
          
          <div className="grid md:grid-cols-4 gap-6 max-w-4xl mx-auto">
            <Card className="text-center hover:shadow-lg transition-all duration-300">
              <CardHeader>
                <div className="text-2xl mb-2">🤝</div>
                <CardTitle className="text-sm">Bem-vindo</CardTitle>
                <CardDescription className="text-xs">Primeiro acesso</CardDescription>
              </CardHeader>
            </Card>
            <Card className="text-center hover:shadow-lg transition-all duration-300">
              <CardHeader>
                <div className="text-2xl mb-2">⭐</div>
                <CardTitle className="text-sm">Primeira Avaliação</CardTitle>
                <CardDescription className="text-xs">Feedback positivo</CardDescription>
              </CardHeader>
            </Card>
            <Card className="text-center hover:shadow-lg transition-all duration-300">
              <CardHeader>
                <div className="text-2xl mb-2">🏆</div>
                <CardTitle className="text-sm">Profissional Ativo</CardTitle>
                <CardDescription className="text-xs">5+ trabalhos concluídos</CardDescription>
              </CardHeader>
            </Card>
            <Card className="text-center hover:shadow-lg transition-all duration-300">
              <CardHeader>
                <div className="text-2xl mb-2">👑</div>
                <CardTitle className="text-sm">Experiente</CardTitle>
                <CardDescription className="text-xs">1 ano na plataforma</CardDescription>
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

// Dashboard for authenticated users
const Dashboard = () => {
  const { user, logout } = useAuth();
  const [jobs, setJobs] = useState([]);
  const [workOffers, setWorkOffers] = useState([]);
  const [myJobs, setMyJobs] = useState([]);
  const [myOffers, setMyOffers] = useState([]);
  const [marketplaceItems, setMarketplaceItems] = useState([]);
  const [myMarketplaceItems, setMyMarketplaceItems] = useState([]);

  useEffect(() => {
    fetchData();
  }, []);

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
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-4">
            <div className="w-8 h-8 bg-green-600 rounded-lg flex items-center justify-center">
              <Users className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900">HeveaTalent</h1>
              <p className="text-sm text-gray-600">Bem-vindo, {user.name}</p>
            </div>
          </div>
          <div className="flex items-center space-x-4">
            {user.user_type === 'professional' && (
              <AchievementBadge />
            )}
            <Button variant="outline" onClick={logout}>Sair</Button>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        <Tabs defaultValue="jobs" className="space-y-6">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="jobs">Central de Empregos</TabsTrigger>
            <TabsTrigger value="marketplace">Marketplace</TabsTrigger>
            <TabsTrigger value="calendar">📅 Calendário Sangria</TabsTrigger>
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
        </Tabs>
      </div>
    </div>
  );
};

// Employer Dashboard Component
const EmployerDashboard = ({ jobs, myJobs, onUpdate }) => {
  return (
    <Tabs defaultValue="browse" className="space-y-6">
      <TabsList className="grid w-full grid-cols-3">
        <TabsTrigger value="browse">Buscar Profissionais</TabsTrigger>
        <TabsTrigger value="post">Publicar Vaga</TabsTrigger>
        <TabsTrigger value="my-jobs">Minhas Vagas</TabsTrigger>
      </TabsList>

      <TabsContent value="browse">
        <ProfessionalsList />
      </TabsContent>

      <TabsContent value="post">
        <JobPostForm onUpdate={onUpdate} />
      </TabsContent>

      <TabsContent value="my-jobs">
        <div className="space-y-4">
          <h2 className="text-2xl font-bold">Minhas Vagas Publicadas</h2>
          <div className="grid gap-4">
            {myJobs.map((job) => (
              <JobCard key={job.id} job={job} showEmployer={false} isOwner={true} onUpdate={onUpdate} />
            ))}
          </div>
          {myJobs.length === 0 && (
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
      await axios.post(`${API}/jobs`, formData);
      setFormData({
        title: "", description: "", location: "", salary_range: "",
        requirements: "", job_type: "full-time"
      });
      onUpdate();
      alert("Vaga publicada com sucesso!");
    } catch (error) {
      alert("Erro ao publicar vaga");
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
      await axios.post(`${API}/work-offers`, formData);
      setFormData({
        title: "", description: "", available_locations: "", expected_salary: "",
        skills: "", availability: "immediate"
      });
      onUpdate();
      alert("Oferta de trabalho criada com sucesso!");
    } catch (error) {
      alert("Erro ao criar oferta");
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
      const submitData = {
        ...formData,
        price: parseFloat(formData.price),
        images: Array.isArray(formData.images) ? formData.images : 
               (formData.images ? formData.images.split('\n').filter(url => url.trim()) : [])
      };
      await axios.post(`${API}/marketplace`, submitData);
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

  const handleFeature = async () => {
    if (window.confirm("Destacar anúncio por 15 dias por R$ 39,90?")) {
      try {
        await axios.post(`${API}/marketplace/${item.id}/feature`);
        onUpdate();
        alert("Anúncio destacado com sucesso! 🔥");
      } catch (error) {
        alert(error.response?.data?.detail || "Erro ao destacar anúncio");
      }
    }
  };

  // Check if item is featured and not expired
  const isFeatured = item.featured && item.featured_until && 
    new Date(item.featured_until) > new Date();

  return (
    <Card className={`hover:shadow-md transition-shadow ${isFeatured ? 'ring-2 ring-orange-400 bg-gradient-to-br from-orange-50 to-yellow-50' : ''}`}>
      {/* Featured Badge */}
      {isFeatured && (
        <div className="absolute top-2 left-2 z-10">
          <Badge className="bg-gradient-to-r from-orange-500 to-red-500 text-white animate-pulse">
            🔥 DESTAQUE
          </Badge>
        </div>
      )}
      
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
                  🔥 Destacar - R$ 39,90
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
    </Card>
  );
};

// Simple Image Manager Component
const ImageManager = ({ images = [], onImagesChange }) => {
  const [imageUrls, setImageUrls] = useState(images);
  const [newImageUrl, setNewImageUrl] = useState('');

  const addImage = () => {
    if (newImageUrl.trim()) {
      const updatedImages = [...imageUrls, newImageUrl.trim()];
      setImageUrls(updatedImages);
      onImagesChange(updatedImages);
      setNewImageUrl('');
    }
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

  return (
    <div className="space-y-4">
      {/* Add New Image */}
      <div className="border border-gray-300 rounded-lg p-4">
        <Label className="text-sm font-medium">Adicionar Nova Imagem/Vídeo</Label>
        <div className="flex space-x-2 mt-2">
          <Input
            value={newImageUrl}
            onChange={(e) => setNewImageUrl(e.target.value)}
            placeholder="Cole a URL da imagem ou vídeo aqui"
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
          💡 Use Google Fotos, Imgur, YouTube ou qualquer URL de imagem/vídeo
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
                        e.target.style.display = 'none';
                        e.target.nextSibling.style.display = 'flex';
                      }}
                    />
                  )}
                  <div 
                    className="w-full h-full flex items-center justify-center bg-red-100 text-red-600"
                    style={{ display: 'none' }}
                  >
                    <div className="text-center">
                      <div className="text-xl mb-1">❌</div>
                      <div className="text-xs">Erro ao carregar</div>
                    </div>
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => removeImage(index)}
                  className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full w-6 h-6 flex items-center justify-center text-sm hover:bg-red-600"
                >
                  ×
                </button>
                <p className="text-xs text-gray-500 mt-1 truncate" title={url}>
                  {url.substring(0, 30)}...
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {imageUrls.length === 0 && (
        <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
          <ShoppingCart className="w-12 h-12 text-gray-400 mx-auto mb-2" />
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
        </CardContent>
      </Card>

      {/* Monthly Summary */}
      {summary && (
        <Card>
          <CardHeader>
            <CardTitle>Resumo Mensal Inteligente</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="text-center p-4 bg-blue-50 rounded-lg">
                <div className="text-2xl font-bold text-blue-600">{summary.summary.total_chuva_mm}mm</div>
                <div className="text-sm text-blue-800">Total Chuva</div>
              </div>
              <div className="text-center p-4 bg-green-50 rounded-lg">
                <div className="text-2xl font-bold text-green-600">{summary.summary.total_producao_kg}kg</div>
                <div className="text-sm text-green-800">Total Produção</div>
              </div>
              <div className="text-center p-4 bg-red-50 rounded-lg">
                <div className="text-2xl font-bold text-red-600">{summary.summary.total_sangria_dias}</div>
                <div className="text-sm text-red-800">Dias de Sangria</div>
              </div>
              <div className="text-center p-4 bg-orange-50 rounded-lg">
                <div className="text-2xl font-bold text-orange-600">{summary.summary.total_reposicao}</div>
                <div className="text-sm text-orange-800">Total Reposições</div>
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

// Bleeding Daily Table Component
const BleedingDailyTable = ({ property, month, records, onUpdate }) => {
  const [editingRecord, setEditingRecord] = useState(null);
  const [formData, setFormData] = useState({});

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

  const handleEdit = (record) => {
    setEditingRecord(record.id);
    setFormData({
      sangria: record.sangria || false,
      reposicao: record.reposicao || 0,
      sangria_perdida: record.sangria_perdida || 0,
      fungicida: record.fungicida || false,
      ethrel: record.ethrel || false,
      atividade_extra: record.atividade_extra || '',
      chuva_mm: record.chuva_mm || 0,
      producao_kg: record.producao_kg || 0,
      observacoes: record.observacoes || ''
    });
  };

  const handleCreate = (date) => {
    setEditingRecord('new');
    setFormData({
      date,
      property_id: property.id,
      sangria: false,
      reposicao: 0,
      sangria_perdida: 0,
      fungicida: false,
      ethrel: false,
      atividade_extra: '',
      chuva_mm: 0,
      producao_kg: 0,
      observacoes: ''
    });
  };

  const handleSave = async () => {
    try {
      if (editingRecord === 'new') {
        await axios.post(`${API}/bleeding-records`, formData);
      } else {
        await axios.put(`${API}/bleeding-records/${editingRecord}`, formData);
      }
      setEditingRecord(null);
      setFormData({});
      onUpdate();
    } catch (error) {
      console.error("Error saving record:", error);
      alert("Erro ao salvar registro!");
    }
  };

  const handleDelete = async (recordId) => {
    if (window.confirm("Tem certeza que deseja deletar este registro?")) {
      try {
        await axios.delete(`${API}/bleeding-records/${recordId}`);
        onUpdate();
      } catch (error) {
        console.error("Error deleting record:", error);
        alert("Erro ao deletar registro!");
      }
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Tabela Diária de Sangria - {new Date(month + '-01').toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' })}</CardTitle>
        <p className="text-sm text-gray-600">Propriedade: {property.name} - {property.culture_age_years} anos de cultivo</p>
      </CardHeader>
      <CardContent>
        <div className="overflow-x-auto">
          <table className="w-full border-collapse border border-gray-300">
            <thead>
              <tr className="bg-gray-50">
                <th className="border border-gray-300 p-2 text-left">Dia</th>
                <th className="border border-gray-300 p-2 text-center">Sangria</th>
                <th className="border border-gray-300 p-2 text-center">Reposição</th>
                <th className="border border-gray-300 p-2 text-center">Sangria Perdida</th>
                <th className="border border-gray-300 p-2 text-center">Fungicida</th>
                <th className="border border-gray-300 p-2 text-center">Ethrel</th>
                <th className="border border-gray-300 p-2 text-center">Atividade Extra</th>
                <th className="border border-gray-300 p-2 text-center">Chuva (mm)</th>
                <th className="border border-gray-300 p-2 text-center">Produção (kg)</th>
                <th className="border border-gray-300 p-2 text-center">Ações</th>
              </tr>
            </thead>
            <tbody>
              {monthDays.map(({ date, day, record }) => (
                <tr key={date} className="hover:bg-gray-50">
                  <td className="border border-gray-300 p-2 font-medium">{day}</td>
                  {editingRecord === record?.id ? (
                    // Editing mode
                    <>
                      <td className="border border-gray-300 p-2">
                        <input 
                          type="checkbox" 
                          checked={formData.sangria} 
                          onChange={(e) => setFormData({...formData, sangria: e.target.checked})}
                        />
                      </td>
                      <td className="border border-gray-300 p-2">
                        <input 
                          type="number" 
                          value={formData.reposicao} 
                          onChange={(e) => setFormData({...formData, reposicao: parseInt(e.target.value) || 0})}
                          className="w-16 p-1 border rounded"
                        />
                      </td>
                      <td className="border border-gray-300 p-2">
                        <input 
                          type="number" 
                          value={formData.sangria_perdida} 
                          onChange={(e) => setFormData({...formData, sangria_perdida: parseInt(e.target.value) || 0})}
                          className="w-16 p-1 border rounded"
                        />
                      </td>
                      <td className="border border-gray-300 p-2">
                        <input 
                          type="checkbox" 
                          checked={formData.fungicida} 
                          onChange={(e) => setFormData({...formData, fungicida: e.target.checked})}
                        />
                      </td>
                      <td className="border border-gray-300 p-2">
                        <input 
                          type="checkbox" 
                          checked={formData.ethrel} 
                          onChange={(e) => setFormData({...formData, ethrel: e.target.checked})}
                        />
                      </td>
                      <td className="border border-gray-300 p-2">
                        <input 
                          type="text" 
                          value={formData.atividade_extra} 
                          onChange={(e) => setFormData({...formData, atividade_extra: e.target.value})}
                          className="w-32 p-1 border rounded"
                          placeholder="Descreva a atividade"
                        />
                      </td>
                      <td className="border border-gray-300 p-2">
                        <input 
                          type="number" 
                          step="0.1"
                          value={formData.chuva_mm} 
                          onChange={(e) => setFormData({...formData, chuva_mm: parseFloat(e.target.value) || 0})}
                          className="w-20 p-1 border rounded"
                        />
                      </td>
                      <td className="border border-gray-300 p-2">
                        <input 
                          type="number" 
                          step="0.1"
                          value={formData.producao_kg} 
                          onChange={(e) => setFormData({...formData, producao_kg: parseFloat(e.target.value) || 0})}
                          className="w-20 p-1 border rounded"
                        />
                      </td>
                      <td className="border border-gray-300 p-2">
                        <div className="flex gap-1">
                          <Button size="sm" onClick={handleSave}>✓</Button>
                          <Button size="sm" variant="outline" onClick={() => setEditingRecord(null)}>✗</Button>
                        </div>
                      </td>
                    </>
                  ) : (
                    // Display mode
                    <>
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
                              <Button size="sm" variant="outline" onClick={() => handleEdit(record)}>✏️</Button>
                              <Button size="sm" variant="outline" onClick={() => handleDelete(record.id)}>🗑️</Button>
                            </>
                          ) : (
                            <Button size="sm" onClick={() => handleCreate(date)}>+</Button>
                          )}
                        </div>
                      </td>
                    </>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </CardContent>
    </Card>
  );
};
          
          {selectedProperty && (
            <div className="mt-4 p-3 bg-blue-50 rounded">
              <p className="text-sm"><strong>Propriedade:</strong> {selectedProperty.name}</p>
              <p className="text-sm"><strong>Localização:</strong> {selectedProperty.location}</p>
              <p className="text-sm"><strong>Idade da Cultura:</strong> {selectedProperty.culture_age_years} anos</p>
              {selectedProperty.total_area_hectares && (
                <p className="text-sm"><strong>Área:</strong> {selectedProperty.total_area_hectares} hectares</p>
              )}
            </div>
          )}
        </CardContent>
      </Card>

      {selectedProperty && <BleedingCalendarView property={selectedProperty} month={currentMonth} activities={activities} onUpdate={loadActivities} />}
      
      {showPropertyForm && (
        <PropertyFormDialog 
          open={showPropertyForm} 
          onClose={() => setShowPropertyForm(false)}
          onUpdate={loadProperties}
        />
      )}
    </div>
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

// Bleeding Calendar View Component
const BleedingCalendarView = ({ property, month, activities, onUpdate }) => {
  const [selectedDate, setSelectedDate] = useState(null);
  const [showActivityForm, setShowActivityForm] = useState(false);

  // Generate calendar days for the month
  const generateCalendarDays = () => {
    const year = parseInt(month.split('-')[0]);
    const monthIndex = parseInt(month.split('-')[1]) - 1;
    const firstDay = new Date(year, monthIndex, 1);
    const lastDay = new Date(year, monthIndex + 1, 0);
    const days = [];

    for (let day = 1; day <= lastDay.getDate(); day++) {
      const date = `${month}-${day.toString().padStart(2, '0')}`;
      const dayActivities = activities.filter(act => act.date === date);
      days.push({ date, day, activities: dayActivities });
    }
    return days;
  };

  const activityTypes = [
    { key: 'sangria', label: 'Sangria', color: 'bg-red-100 text-red-700', icon: '🔪' },
    { key: 'reposicao', label: 'Reposição', color: 'bg-blue-100 text-blue-700', icon: '🔄' },
    { key: 'fungicida', label: 'Fungicida', color: 'bg-purple-100 text-purple-700', icon: '🧪' },
    { key: 'estimulacao', label: 'Estimulação', color: 'bg-orange-100 text-orange-700', icon: '⚡' },
    { key: 'recolhimento', label: 'Recolhimento', color: 'bg-green-100 text-green-700', icon: '📦' },
    { key: 'atividade_extra', label: 'Atividade Extra', color: 'bg-gray-100 text-gray-700', icon: '➕' }
  ];

  const calendarDays = generateCalendarDays();

  return (
    <Card>
      <CardHeader>
        <CardTitle>Calendário de Atividades - {new Date(month + '-01').toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' })}</CardTitle>
        <div className="flex flex-wrap gap-2">
          {activityTypes.map(type => (
            <Badge key={type.key} className={type.color}>
              {type.icon} {type.label}
            </Badge>
          ))}
        </div>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-7 gap-1 mb-4">
          {['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb'].map(day => (
            <div key={day} className="p-2 text-center text-sm font-medium bg-gray-100 rounded">
              {day}
            </div>
          ))}
        </div>
        
        <div className="grid grid-cols-7 gap-1">
          {calendarDays.map(({ date, day, activities: dayActivities }) => (
            <div 
              key={date}
              className="min-h-[120px] p-1 border rounded cursor-pointer hover:bg-gray-50"
              onClick={() => {
                setSelectedDate(date);
                setShowActivityForm(true);
              }}
            >
              <div className="text-sm font-medium mb-1">{day}</div>
              <div className="space-y-1">
                {activityTypes.map(type => {
                  const typeActivities = dayActivities.filter(act => act.activity_type === type.key);
                  if (typeActivities.length === 0) return null;
                  
                  return (
                    <div key={type.key} className="text-xs">
                      <div className={`px-1 py-0.5 rounded ${type.color}`}>
                        {type.icon}
                        {type.key === 'recolhimento' && (
                          <span className="ml-1 font-medium">
                            {typeActivities.reduce((sum, act) => sum + (act.weight_kg || 0), 0)}kg
                          </span>
                        )}
                        {type.key !== 'recolhimento' && typeActivities.length > 0 && (
                          <span className="ml-1">({typeActivities.length})</span>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </CardContent>
      
      {showActivityForm && (
        <ActivityFormDialog 
          open={showActivityForm}
          onClose={() => setShowActivityForm(false)}
          property={property}
          date={selectedDate}
          existingActivities={activities.filter(act => act.date === selectedDate)}
          onUpdate={onUpdate}
        />
      )}
    </Card>
  );
};

// Activity Form Dialog
const ActivityFormDialog = ({ open, onClose, property, date, existingActivities, onUpdate }) => {
  const [activities, setActivities] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (open) {
      // Initialize with existing activities or empty forms
      const activityTypes = ['sangria', 'reposicao', 'fungicida', 'estimulacao', 'recolhimento', 'atividade_extra'];
      const initialActivities = activityTypes.map(type => {
        const existing = existingActivities.find(act => act.activity_type === type);
        return existing || {
          activity_type: type,
          description: '',
          weight_kg: type === 'recolhimento' ? '' : null,
          quantity: type !== 'recolhimento' ? '' : null,
          notes: ''
        };
      });
      setActivities(initialActivities);
    }
  }, [open, existingActivities]);

  const handleSave = async () => {
    setLoading(true);
    try {
      // Delete existing activities for this date
      await Promise.all(
        existingActivities.map(act => 
          axios.delete(`${API}/bleeding-activities/${act.id}`)
        )
      );

      // Create new activities (only non-empty ones)
      const validActivities = activities.filter(act => 
        act.description || act.weight_kg || act.quantity || act.notes
      );

      await Promise.all(
        validActivities.map(act => 
          axios.post(`${API}/bleeding-activities`, {
            property_id: property.id,
            date: date,
            activity_type: act.activity_type,
            description: act.description || null,
            weight_kg: act.weight_kg ? parseFloat(act.weight_kg) : null,
            quantity: act.quantity || null,
            notes: act.notes || null
          })
        )
      );

      onUpdate();
      onClose();
      alert("Atividades salvas com sucesso!");
    } catch (error) {
      alert("Erro ao salvar atividades: " + (error.response?.data?.detail || error.message));
    }
    setLoading(false);
  };

  const updateActivity = (index, field, value) => {
    const updated = [...activities];
    updated[index] = { ...updated[index], [field]: value };
    setActivities(updated);
  };

  const activityLabels = {
    sangria: { label: 'Sangria', icon: '🔪', color: 'border-red-200' },
    reposicao: { label: 'Reposição', icon: '🔄', color: 'border-blue-200' },
    fungicida: { label: 'Fungicida', icon: '🧪', color: 'border-purple-200' },
    estimulacao: { label: 'Estimulação', icon: '⚡', color: 'border-orange-200' },
    recolhimento: { label: 'Recolhimento', icon: '📦', color: 'border-green-200' },
    atividade_extra: { label: 'Atividade Extra', icon: '➕', color: 'border-gray-200' }
  };

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="max-w-4xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>
            Atividades do Dia - {new Date(date + 'T00:00:00').toLocaleDateString('pt-BR')}
          </DialogTitle>
          <DialogDescription>
            Propriedade: {property.name} | Cultura: {property.culture_age_years} anos
          </DialogDescription>
        </DialogHeader>
        
        <div className="grid md:grid-cols-2 gap-4">
          {activities.map((activity, index) => {
            const config = activityLabels[activity.activity_type];
            return (
              <Card key={activity.activity_type} className={`border-2 ${config.color}`}>
                <CardHeader className="pb-3">
                  <CardTitle className="text-sm flex items-center">
                    {config.icon} {config.label}
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-2">
                  <div>
                    <Label className="text-xs">Descrição</Label>
                    <Input
                      value={activity.description || ''}
                      onChange={(e) => updateActivity(index, 'description', e.target.value)}
                      placeholder={`Descrever ${config.label.toLowerCase()}...`}
                      className="text-sm"
                    />
                  </div>
                  
                  {activity.activity_type === 'recolhimento' ? (
                    <div>
                      <Label className="text-xs">Peso (kg)</Label>
                      <Input
                        type="number"
                        step="0.1"
                        value={activity.weight_kg || ''}
                        onChange={(e) => updateActivity(index, 'weight_kg', e.target.value)}
                        placeholder="Ex: 25.5"
                        className="text-sm"
                      />
                    </div>
                  ) : (
                    <div>
                      <Label className="text-xs">Quantidade</Label>
                      <Input
                        value={activity.quantity || ''}
                        onChange={(e) => updateActivity(index, 'quantity', e.target.value)}
                        placeholder="Ex: 500ml, 10 árvores..."
                        className="text-sm"
                      />
                    </div>
                  )}
                  
                  <div>
                    <Label className="text-xs">Observações</Label>
                    <Textarea
                      value={activity.notes || ''}
                      onChange={(e) => updateActivity(index, 'notes', e.target.value)}
                      placeholder="Observações adicionais..."
                      rows={2}
                      className="text-sm"
                    />
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>
        
        <div className="flex space-x-2 pt-4">
          <Button onClick={handleSave} disabled={loading} className="flex-1">
            {loading ? "Salvando..." : "Salvar Atividades"}
          </Button>
          <Button variant="outline" onClick={onClose}>Cancelar</Button>
        </div>
      </DialogContent>
    </Dialog>
  );
};

const MainRoute = () => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? <Dashboard /> : <LandingPage />;
};

export default App;