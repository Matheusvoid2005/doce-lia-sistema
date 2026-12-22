# Ajuda: guia do professor E21
"""Cadastro, login e logout. A mesma tela de login serve à Dona Lia (equipe) e ao cliente."""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, resolve_url
from django.views.generic import CreateView

from .forms import CadastroForm
from .limite_login import (chave_tentativas_login, limpar_tentativas_login, registrar_falha_login,
                           tentativas_bloqueadas)


class CadastroView(CreateView):
    """Cria a conta do cliente (nunca da equipe: is_staff fica False) e já entra com ela."""

    form_class = CadastroForm
    template_name = "contas/cadastro.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.info(request, "Você já está com a sua conta aberta.")
            return redirect("inicio")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        usuario = form.save()
        login(self.request, usuario)
        messages.success(self.request, f"Conta criada! Olá, {usuario.first_name}.")
        return redirect("inicio")

    def form_invalid(self, form):
        messages.error(self.request, "A conta não foi criada. Confira os campos marcados.")
        return super().form_invalid(form)


class EntrarView(LoginView):
    """Login com o resultado em mensagem (toast). Sem ?next=: a equipe vai para o painel, o cliente para o início."""

    def post(self, request, *args, **kwargs):
        self.chave_tentativas = chave_tentativas_login(request.POST.get("username", ""), request.META)
        if tentativas_bloqueadas(self.chave_tentativas):
            messages.error(request, "Muitas tentativas de login. Tente novamente em 15 minutos.")
            form = self.get_form_class()(request=request)
            return self.render_to_response(self.get_context_data(form=form))
        return super().post(request, *args, **kwargs)

    def get_default_redirect_url(self):
        if self.request.user.is_staff:
            return resolve_url("painel")
        return super().get_default_redirect_url()

    def form_valid(self, form):
        limpar_tentativas_login(self.chave_tentativas)
        usuario = form.get_user()
        messages.success(self.request, f"Olá, {usuario.first_name or usuario.get_username()}! Você entrou.")
        return super().form_valid(form)

    def form_invalid(self, form):
        bloqueadas = registrar_falha_login(self.chave_tentativas)
        if bloqueadas:
            messages.error(self.request, "Muitas tentativas de login. Tente novamente em 15 minutos.")
        else:
            messages.error(self.request, "Usuário ou senha errados. Maiúscula e minúscula fazem diferença.")
        return super().form_invalid(form)


class SairView(LogoutView):
    """Logout com aviso de saída (toast). O carrinho sai junto: o logout apaga a sessão inteira."""

    def post(self, request, *args, **kwargs):
        resposta = super().post(request, *args, **kwargs)
        messages.info(request, "Você saiu da sua conta.")
        return resposta
