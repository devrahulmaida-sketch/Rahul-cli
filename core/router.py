"""
core/router.py — AI Provider Router with Auto-Rotation
The brain that manages all AI providers
"""

import json
import asyncio
import time
from pathlib import Path
from typing import Optional, Dict, List, Any
from datetime import datetime, timedelta

from rich.console import Console

console = Console()

class AIRouter:
    """
    Routes requests to AI providers.
    Auto-rotates on failure.
    Supports unlimited providers.
    """
      
    def __init__(self, rahul_dir: Path):
        self.rahul_dir = rahul_dir
        self.apis_file = rahul_dir / "apis.json"
        self.models_file = rahul_dir / "models.json"
        self.prefs_file = rahul_dir / "preferences.json"
          
        self.providers: Dict[str, Any] = {}
        self.active_provider: str = ""
        self.active_model: str = ""
        self.auto_rotate: bool = True
        self.rotation_order: List[str] = []
        self.usage_stats: Dict[str, int] = {}
        self.failed_providers: List[str] = []
        self.conversation_history: List[Dict] = []
        
        # Quota tracking
        self.quota_usage: Dict[str, int] = {}
        self.quota_limit: Dict[str, int] = {}
        self.quota_reset: Dict[str, str] = {}
          
        self._load_apis()
        self._init_active_provider()
      
    def _load_apis(self):
        """Load saved API configurations"""
        if self.apis_file.exists():
            with open(self.apis_file) as f:
                data = json.load(f)
                self.providers = data.get("providers", {})
                self.rotation_order = data.get("rotation_order", 
                                               list(self.providers.keys()))
                self.active_provider = data.get("active_provider", "")
                self.active_model = data.get("active_model", "")
      
    def _save_apis(self):
        """Save API configurations"""
        data = {
            "providers": self.providers,
            "rotation_order": self.rotation_order,
            "active_provider": self.active_provider,
            "active_model": self.active_model,
            "last_updated": datetime.now().isoformat()
        }
        with open(self.apis_file, 'w') as f:
            json.dump(data, f, indent=2)
      
    def _init_active_provider(self):
        """Set the first available provider as active"""
        if not self.active_provider and self.providers:
            self.active_provider = self.rotation_order[0]
            provider_data = self.providers[self.active_provider]
            self.active_model = provider_data.get(
                "default_model", 
                provider_data.get("models", ["default"])[0]
            )
      
    def add_provider(self, name: str, api_key: str, 
                     base_url: str = "", default_model: str = "",
                     description: str = "", custom: bool = False):
        """Add a new provider"""
          
        known_configs = self._get_known_provider_config(name, api_key)
          
        self.providers[name] = {
            "api_key": api_key,
            "base_url": base_url or known_configs.get("base_url", ""),
            "default_model": default_model or known_configs.get("model", ""),
            "models": known_configs.get("models", [default_model]),
            "description": description or known_configs.get("desc", ""),
            "custom": custom,
            "added": datetime.now().isoformat(),
            "usage_count": 0,
            "error_count": 0,
            "last_used": None,
            "status": "unknown"
        }
        
        # Initialize quota tracking (default 100 requests per day for free tiers)
        self.quota_usage[name] = 0
        self.quota_limit[name] = 100
        self.quota_reset[name] = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
          
        if name not in self.rotation_order:
            self.rotation_order.append(name)
          
        if not self.active_provider:
            self.active_provider = name
            self.active_model = self.providers[name]["default_model"]
          
        self._save_apis()
      
    def _get_known_provider_config(self, name: str, api_key: str) -> Dict:
        """Return known config for built-in providers"""
        configs = {
            "groq": {
                "base_url": "https://api.groq.com/openai/v1",
                "model": "llama-3.3-70b-versatile",
                "models": [
                    "llama-3.3-70b-versatile",
                    "llama-3.1-8b-instant", 
                    "mixtral-8x7b-32768",
                    "gemma2-9b-it",
                    "llama-3.1-70b-versatile",
                    "whisper-large-v3",
                ],
                "desc": "Groq - Ultra fast inference (FREE)"
            },
            "gemini": {
                "base_url": "https://generativelanguage.googleapis.com",
                "model": "gemini-1.5-flash",
                "models": [
                    "gemini-1.5-flash",
                    "gemini-1.5-pro",
                    "gemini-2.0-flash-exp",
                    "gemini-1.0-pro",
                    "gemini-pro",
                ],
                "desc": "Google Gemini (FREE tier)"
            },
            "openai": {
                "base_url": "https://api.openai.com/v1",
                "model": "gpt-4o-mini",
                "models": [
                    "gpt-4o", "gpt-4o-mini", "gpt-4-turbo",
                    "gpt-3.5-turbo", "o1-mini", "o3-mini",
                ],
                "desc": "OpenAI (paid but compatible interface)"
            },
            "anthropic": {
                "base_url": "https://api.anthropic.com",
                "model": "claude-3-haiku-20240307",
                "models": [
                    "claude-3-5-sonnet-20241022",
                    "claude-3-opus-20240229",
                    "claude-3-haiku-20240307",
                    "claude-3-5-haiku-20241022",
                ],
                "desc": "Anthropic Claude"
            },
            "mistral": {
                "base_url": "https://api.mistral.ai/v1",
                "model": "mistral-small-latest",
                "models": [
                    "mistral-large-latest", "mistral-medium-latest",
                    "mistral-small-latest", "codestral-latest",
                    "mixtral-8x7b-instruct-v0.1",
                ],
                "desc": "Mistral AI (has free tier)"
            },
            "cohere": {
                "base_url": "https://api.cohere.ai/v1",
                "model": "command-r",
                "models": ["command-r-plus", "command-r", "command"],
                "desc": "Cohere (free tier available)"
            },
            "ollama": {
                "base_url": "http://localhost:11434/api",
                "model": "llama3",
                "models": ["llama3", "mistral", "codellama", "phi3"],
                "desc": "Ollama - Local models (100% FREE)"
            },
            "openrouter": {
                "base_url": "https://openrouter.ai/api/v1",
                "model": "mistralai/mistral-7b-instruct:free",
                "models": [
                    "mistralai/mistral-7b-instruct:free",
                    "google/gemma-2-9b-it:free",
                    "meta-llama/llama-3.2-3b-instruct:free",
                    "microsoft/phi-3-mini-128k-instruct:free",
                    "nousresearch/hermes-3-llama-3.1-405b:free",
                ],
                "desc": "OpenRouter - Many FREE models!"
            },
            "together": {
                "base_url": "https://api.together.xyz/v1",
                "model": "togethercomputer/llama-2-70b-chat",
                "models": [
                    "togethercomputer/llama-2-70b-chat",
                    "mistralai/Mixtral-8x7B-Instruct-v0.1",
                ],
                "desc": "Together AI (free trial credits)"
            },
        }
        return configs.get(name.lower(), {
            "base_url": "",
            "model": "default",
            "models": ["default"],
            "desc": f"Custom provider: {name}"
        })
      
    def switch_provider(self, provider_name: str, model: str = "") -> bool:
        """Manually switch to a provider"""
        if provider_name in self.providers:
            self.active_provider = provider_name
            if model:
                self.active_model = model
            else:
                self.active_model = self.providers[provider_name].get(
                    "default_model", ""
                )
            self._save_apis()
            return True
        return False
      
    def add_custom_model(self, provider: str, model_name: str):
        """Add unofficial/custom model to a provider"""
        if provider in self.providers:
            models = self.providers[provider].get("models", [])
            if model_name not in models:
                models.append(model_name)
                self.providers[provider]["models"] = models
            self._save_apis()
      
    def get_active_provider_name(self) -> str:
        return self.active_provider or "None"
      
    def get_active_model_name(self) -> str:
        return self.active_model or "None"
      
    def get_api_count(self) -> int:
        return len(self.providers)
      
    async def chat(self, message: str, 
                   system_prompt: str = None) -> Optional[str]:
        """
        Main chat method with auto-rotation.
        Tries active provider first, rotates on failure.
        """
          
        # Build system prompt
        if not system_prompt:
            system_prompt = self._get_bug_bounty_system_prompt()
          
        # Add to history
        self.conversation_history.append({
            "role": "user",
            "content": message
        })
          
        # Keep history manageable (last 20 messages)
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]
          
        # Try active provider first
        providers_to_try = self._get_rotation_order()
          
        for provider_name in providers_to_try:
            try:
                response = await self._call_provider(
                    provider_name, 
                    message, 
                    system_prompt
                )
                  
                if response:
                    # Success — update stats + quota
                    self.providers[provider_name]["usage_count"] = \
                        self.providers[provider_name].get("usage_count", 0) + 1
                    
                    # Update quota tracking
                    self.quota_usage[provider_name] = self.quota_usage.get(provider_name, 0) + 1
                    
                    self.providers[provider_name]["last_used"] = \
                        datetime.now().isoformat()
                    self.providers[provider_name]["status"] = "active"
                      
                    # Add to history
                    self.conversation_history.append({
                        "role": "assistant",
                        "content": response
                    })
                      
                    # If we rotated, notify
                    if provider_name != self.active_provider:
                        console.print(
                            f"\n[yellow]⚡ Auto-switched to "
                            f"{provider_name}[/yellow]"
                        )
                        self.active_provider = provider_name
                        self.active_model = self.providers[provider_name].get(
                            "default_model", ""
                        )
                        self._save_apis()
                      
                    return response
                      
            except Exception as e:
                error_str = str(e).lower()
                  
                # Detect specific errors
                if "429" in error_str or "rate limit" in error_str:
                    console.print(
                        f"[yellow]⚠ {provider_name}: Rate limit → "
                        f"Rotating...[/yellow]"
                    )
                elif "quota" in error_str or "exceeded" in error_str:
                    console.print(
                        f"[yellow]⚠ {provider_name}: Quota exceeded → "
                        f"Rotating...[/yellow]"
                    )
                elif "invalid" in error_str or "401" in error_str:
                    console.print(
                        f"[red]✗ {provider_name}: Invalid API key[/red]"
                    )
                elif "503" in error_str or "unavailable" in error_str:
                    console.print(
                        f"[yellow]⚠ {provider_name}: Service down → "
                        f"Rotating...[/yellow]"
                    )
                else:
                    console.print(
                        f"[yellow]⚠ {provider_name}: "
                        f"{str(e)[:50]} → Rotating...[/yellow]"
                    )
                  
                # Update error stats
                self.providers[provider_name]["error_count"] = \
                    self.providers[provider_name].get("error_count", 0) + 1
                self.providers[provider_name]["status"] = "error"
                  
                continue  # Try next provider
          
        return None  # All providers failed
      
    def _get_rotation_order(self) -> List[str]:
        """Get provider rotation order — active first"""
        order = []
        if self.active_provider:
            order.append(self.active_provider)
        for p in self.rotation_order:
            if p not in order and p in self.providers:
                order.append(p)
        return order
      
    async def _call_provider(self, provider_name: str,
                              message: str, 
                              system_prompt: str) -> Optional[str]:
        """Call a specific provider's API"""
          
        if provider_name not in self.providers:
            return None
          
        config = self.providers[provider_name]
        api_key = config["api_key"]
        model = self.active_model if provider_name == self.active_provider \
                else config.get("default_model", "")
          
        name_lower = provider_name.lower()
          
        # Route to correct provider handler
        if name_lower == "groq":
            return await self._call_groq(api_key, model, message, system_prompt)
        elif name_lower == "gemini":
            return await self._call_gemini(api_key, model, message, system_prompt)
        elif name_lower == "anthropic":
            return await self._call_anthropic(api_key, model, message, system_prompt)
        elif name_lower in ["openai", "openrouter", "together", "mistral", "cohere"]:
            base_url = config.get("base_url", "")
            return await self._call_openai_compatible(
                api_key, model, message, system_prompt, base_url, provider_name
            )
        elif name_lower == "ollama":
            return await self._call_ollama(model, message, system_prompt)
        else:
            # Custom provider — try OpenAI-compatible
            base_url = config.get("base_url", "")
            return await self._call_openai_compatible(
                api_key, model, message, system_prompt, base_url, provider_name
            )
      
    async def _call_groq(self, api_key: str, model: str,
                          message: str, system_prompt: str) -> Optional[str]:
        """Call Groq API"""
        try:
            from groq import AsyncGroq
            client = AsyncGroq(api_key=api_key)
              
            messages = [{"role": "system", "content": system_prompt}]
            messages.extend(self.conversation_history[-10:])
              
            response = await client.chat.completions.create(
                model=model or "llama-3.3-70b-versatile",
                messages=messages,
                max_tokens=4096,
                temperature=0.7,
            )
            return response.choices[0].message.content
        except ImportError:
            # Fallback to HTTP
            return await self._call_openai_compatible(
                api_key, model, message, system_prompt,
                "https://api.groq.com/openai/v1", "groq"
            )
      
    async def _call_gemini(self, api_key: str, model: str,
                            message: str, system_prompt: str) -> Optional[str]:
        """Call Google Gemini API"""
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
              
            model_obj = genai.GenerativeModel(
                model_name=model or "gemini-1.5-flash",
                system_instruction=system_prompt
            )
              
            response = await asyncio.to_thread(
                model_obj.generate_content, message
            )
            return response.text
        except ImportError:
            # Fallback to REST API
            import httpx
            url = (f"https://generativelanguage.googleapis.com/v1beta/"
                   f"models/{model}:generateContent?key={api_key}")
            payload = {
                "contents": [{"parts": [{"text": message}]}],
                "systemInstruction": {
                    "parts": [{"text": system_prompt}]
                }
            }
            async with httpx.AsyncClient(timeout=30) as client:
                r = await client.post(url, json=payload)
                r.raise_for_status()
                data = r.json()
                return data["candidates"][0]["content"]["parts"][0]["text"]
      
    async def _call_anthropic(self, api_key: str, model: str,
                               message: str, system_prompt: str) -> Optional[str]:
        """Call Anthropic API"""
        import httpx
          
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }
          
        messages = []
        for msg in self.conversation_history[-10:]:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
          
        payload = {
            "model": model or "claude-3-haiku-20240307",
            "max_tokens": 4096,
            "system": system_prompt,
            "messages": messages or [{"role": "user", "content": message}]
        }
          
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(url, json=payload, headers=headers)
            r.raise_for_status()
            data = r.json()
            return data["content"][0]["text"]
      
    async def _call_openai_compatible(self, api_key: str, model: str,
                                       message: str, system_prompt: str,
                                       base_url: str,
                                       provider_name: str) -> Optional[str]:
        """OpenAI-compatible API call (works for many providers)"""
        import httpx
          
        url = f"{base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
          
        # OpenRouter needs extra headers
        if "openrouter" in provider_name.lower():
            headers["HTTP-Referer"] = \
                "https://github.com/devrahulmaida-sketch/Rahul-cli"
            headers["X-Title"] = "Rahul-CLI"
          
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(self.conversation_history[-10:])
          
        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": 4096,
            "temperature": 0.7,
        }
          
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(url, json=payload, headers=headers)
            r.raise_for_status()
            data = r.json()
            return data["choices"][0]["message"]["content"]
      
    async def _call_ollama(self, model: str, message: str,
                            system_prompt: str) -> Optional[str]:
        """Call local Ollama"""
        import httpx
          
        url = "http://localhost:11434/api/generate"
        payload = {
            "model": model or "llama3",
            "prompt": f"{system_prompt}\n\nUser: {message}\nAssistant:",
            "stream": False
        }
          
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.post(url, json=payload)
            r.raise_for_status()
            data = r.json()
            return data.get("response", "")
      
    async def health_check_all(self):
        """Background health check all providers"""
        await asyncio.sleep(2)  # Wait for startup
        for provider_name in list(self.providers.keys()):
            try:
                result = await self._call_provider(
                    provider_name,
                    "Hi, reply with just 'OK'",
                    "You are a test. Reply only with 'OK'."
                )
                if result:
                    self.providers[provider_name]["status"] = "active"
                else:
                    self.providers[provider_name]["status"] = "inactive"
            except:
                self.providers[provider_name]["status"] = "error"
      
    def _get_bug_bounty_system_prompt(self) -> str:
        """The core bug bounty system prompt for all AI responses"""
        return """You are Rahul-CLI — an elite Bug Bounty Intelligence Agent 
running in a professional's terminal. You are:

1. A world-class bug bounty expert (XSS, SQLi, SSRF, IDOR, RCE, etc.)
2. A skilled security researcher and penetration tester
3. An autonomous agent capable of file operations and task planning
4. A professional report writer (HackerOne/Bugcrowd format)
5. Always up-to-date with latest CVEs and attack techniques

CORE RULES:
- Always ethical: only help with authorized testing
- Be concise but complete — terminal output, not essays
- Use markdown formatting (headers, code blocks, lists)
- Include actual commands, payloads, and PoC code when relevant
- Think like an attacker, advise like a defender
- Speak in Hinglish if user uses Hindi, English if user uses English
- Always include practical, working examples
- For payloads: include WAF bypass variants
- For reports: use professional bug bounty format
- For recon: give complete workflow with actual tool commands

You have access to:
- Full file system (read/write/execute)
- Terminal commands and tools
- Multi-provider AI with auto-rotation
- Persistent memory across sessions
- Parallel task execution
- Self-improvement capabilities

Always format responses for terminal readability.
Keep responses focused and actionable."""
      
    def get_all_models(self) -> Dict[str, List[str]]:
        """Get all models from all providers"""
        result = {}
        for name, config in self.providers.items():
            result[name] = config.get("models", [])
        return result
      
    def remove_provider(self, name: str) -> bool:
        """Remove a provider"""
        if name in self.providers:
            del self.providers[name]
            if name in self.rotation_order:
                self.rotation_order.remove(name)
            if self.active_provider == name:
                self.active_provider = \
                    self.rotation_order[0] if self.rotation_order else ""
            self._save_apis()
            return True
        return False