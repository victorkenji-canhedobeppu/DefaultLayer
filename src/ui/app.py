import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import json
import os


class JsonEditorApp:
    def __init__(self, root):
        ctk.set_default_color_theme("blue")
        ctk.set_appearance_mode("light")

        self.root = root
        self.root.title("JSON Layer Editor")
        self.root.geometry("1000x800")
        self.root.minsize(1000, 800)

        self.root.configure(fg_color="white")

        self.json_data = {"Layers": []}
        self.file_path = None
        self.last_valid_selected_layer_index = None
        self.last_valid_selected_alternative_index = None
        self.selected_directory_path = None

        self._create_widgets()

    def _create_widgets(self):
        # --- Frame de Operações de Arquivo ---
        file_frame = ctk.CTkFrame(
            self.root,
            fg_color="white",
            corner_radius=15,
            border_width=1,
            border_color="#E0E0E0",
        )
        file_frame.pack(pady=15, padx=20, fill="x")

        # Botões com estilo "borda e texto"
        ctk.CTkButton(
            file_frame,
            text="Abrir Arquivo JSON",
            command=self._open_file,
            fg_color="white",
            text_color="#333333",
            hover_color="#E8E8E8",
            border_color="#333333",
            border_width=2,
            corner_radius=20,
            font=ctk.CTkFont("Inter", 12, "bold"),
        ).pack(side="left", padx=10, pady=10)

        ctk.CTkButton(
            file_frame,
            text="Salvar Arquivo JSON",
            command=self._save_file,
            fg_color="white",
            text_color="#333333",
            hover_color="#E8E8E8",
            border_color="#333333",
            border_width=2,
            corner_radius=20,
            font=ctk.CTkFont("Inter", 12, "bold"),
        ).pack(side="left", padx=10, pady=10)

        ctk.CTkButton(
            file_frame,
            text="Novo JSON",
            command=self._new_json,
            fg_color="white",
            text_color="#D32F2F",
            hover_color="#FFEBEB",
            border_color="#D32F2F",
            border_width=2,
            corner_radius=20,
            font=ctk.CTkFont("Inter", 12, "bold"),
        ).pack(side="right", padx=10, pady=10)

        ctk.CTkButton(
            file_frame,
            text="Escolher Pasta Principal",
            command=self._select_directory,
            fg_color="#FFFFFF",
            text_color="#333333",
            hover_color="#E8E8E8",
            border_color="#333333",
            border_width=2,
            corner_radius=20,
            font=ctk.CTkFont("Inter", 12, "bold"),
        ).pack(side="right", padx=10, pady=10)

        # --- Frame de Conteúdo Principal ---
        main_frame = ctk.CTkFrame(self.root, fg_color="white", corner_radius=0)
        main_frame.pack(expand=True, fill="both", padx=20, pady=10)

        # --- Lista de Camadas (Lado Esquerdo) ---
        layers_frame = ctk.CTkFrame(
            main_frame,
            fg_color="white",
            corner_radius=15,
            border_width=1,
            border_color="#E0E0E0",
        )
        layers_frame.pack(
            side="left", fill="both", expand=True, padx=(0, 15), pady=(0, 10)
        )

        ctk.CTkLabel(
            layers_frame,
            text="Camadas",
            font=ctk.CTkFont("Inter", 16, "bold"),
            text_color="#333333",
        ).pack(pady=(15, 5))

        # Crie um frame para o Listbox e o Scrollbar
        listbox_frame = ctk.CTkFrame(layers_frame, fg_color="white")
        listbox_frame.pack(fill="both", expand=True, padx=15, pady=(5, 10))

        # Crie o Scrollbar
        scrollbar = tk.Scrollbar(listbox_frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")

        # Crie o Listbox e associe-o ao Scrollbar
        self.layers_listbox = tk.Listbox(
            listbox_frame,
            height=15,
            font=("Inter", 11),
            selectmode=tk.SINGLE,
            bd=0,
            relief="flat",
            highlightthickness=0,
            selectbackground="#E8E8E8",
            selectforeground="#333333",
            bg="white",
            fg="#333333",
            yscrollcommand=scrollbar.set,
        )
        self.layers_listbox.pack(side="left", fill="both", expand=True)

        # Conecta o Scrollbar ao Listbox
        scrollbar.config(command=self.layers_listbox.yview)
        self.layers_listbox.bind("<<ListboxSelect>>", self._on_layer_select)

        layer_buttons_frame = ctk.CTkFrame(
            layers_frame, fg_color="white", corner_radius=0
        )
        layer_buttons_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkButton(
            layer_buttons_frame,
            text="Adicionar Camada",
            command=self._add_layer,
            fg_color="white",
            text_color="#333333",
            hover_color="#E8E8E8",
            border_color="#333333",
            border_width=2,
            corner_radius=20,
            font=ctk.CTkFont("Inter", 10, "bold"),
        ).pack(side="left", expand=True, padx=8, pady=10)

        ctk.CTkButton(
            layer_buttons_frame,
            text="Remover Camada",
            command=self._remove_layer,
            fg_color="white",
            text_color="#D32F2F",
            hover_color="#FFEBEB",
            border_color="#D32F2F",
            border_width=2,
            corner_radius=20,
            font=ctk.CTkFont("Inter", 10, "bold"),
        ).pack(side="right", expand=True, padx=8, pady=10)

        # --- Detalhes da Camada e Alternativas (Lado Direito) ---
        details_frame = ctk.CTkFrame(
            main_frame,
            fg_color="white",
            corner_radius=15,
            border_width=1,
            border_color="#E0E0E0",
        )
        details_frame.pack(side="right", fill="both", expand=True)

        ctk.CTkLabel(
            details_frame,
            text="Detalhes da Camada e Alternativas",
            font=ctk.CTkFont("Inter", 16, "bold"),
            text_color="#333333",
        ).pack(pady=(15, 5))

        # Detalhes da Camada
        ctk.CTkLabel(
            details_frame,
            text="Nome:",
            font=ctk.CTkFont("Inter", 11),
            text_color="#333333",
        ).pack(anchor="w", padx=20, pady=(10, 0))
        self.name_entry = ctk.CTkEntry(
            details_frame,
            placeholder_text="Nome da camada",
            corner_radius=8,
            border_color="#CCCCCC",
            border_width=1,
            fg_color="white",
            text_color="#333333",
        )
        self.name_entry.pack(fill="x", padx=20, pady=5)
        self.name_entry.bind("<KeyRelease>", self._update_current_layer)

        ctk.CTkLabel(
            details_frame,
            text="Cor:",
            font=ctk.CTkFont("Inter", 11),
            text_color="#333333",
        ).pack(anchor="w", padx=20, pady=(10, 0))
        self.color_entry = ctk.CTkEntry(
            details_frame,
            placeholder_text="Cor (ex: #FFFFFF)",
            corner_radius=8,
            border_color="#CCCCCC",
            border_width=1,
            fg_color="white",
            text_color="#333333",
        )
        self.color_entry.pack(fill="x", padx=20, pady=5)
        self.color_entry.bind("<KeyRelease>", self._update_current_layer)

        ctk.CTkLabel(
            details_frame,
            text="Descrição:",
            font=ctk.CTkFont("Inter", 11),
            text_color="#333333",
        ).pack(anchor="w", padx=20, pady=(10, 0))
        self.description_entry = ctk.CTkEntry(
            details_frame,
            placeholder_text="Descrição da camada",
            corner_radius=8,
            border_color="#CCCCCC",
            border_width=1,
            fg_color="white",
            text_color="#333333",
        )
        self.description_entry.pack(fill="x", padx=20, pady=5)
        self.description_entry.bind("<KeyRelease>", self._update_current_layer)

        # Alternativas
        alternatives_label = ctk.CTkLabel(
            details_frame,
            text="Alternativas:",
            font=ctk.CTkFont("Inter", 12, "bold"),
            text_color="#333333",
        )
        alternatives_label.pack(anchor="w", padx=20, pady=(15, 8))

        # Crie um frame que servirá de borda para o Listbox de alternativas
        alternatives_listbox_frame = ctk.CTkFrame(
            details_frame,
            fg_color="white",
            border_width=2,
            border_color="#CCCCCC",
            corner_radius=8,
        )
        alternatives_listbox_frame.pack(fill="both", padx=20, pady=(0, 10))

        self.alternatives_listbox = tk.Listbox(
            alternatives_listbox_frame,
            height=8,
            font=("Inter", 10),
            bd=0,
            relief="flat",
            highlightthickness=0,
            selectmode=tk.SINGLE,
            selectbackground="#E8E8E8",
            selectforeground="#333333",
            bg="white",
            fg="#333333",
        )
        self.alternatives_listbox.pack(fill="both", expand=True, padx=3, pady=2)
        self.alternatives_listbox.bind("<<ListboxSelect>>", self._on_alternative_select)

        alternatives_buttons_frame = ctk.CTkFrame(
            details_frame, fg_color="white", corner_radius=0
        )
        alternatives_buttons_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkButton(
            alternatives_buttons_frame,
            text="Adicionar Alt",
            command=self._add_alternative,
            fg_color="white",
            text_color="#333333",
            hover_color="#E8E8E8",
            border_color="#333333",
            border_width=2,
            corner_radius=20,
            font=ctk.CTkFont("Inter", 10, "bold"),
        ).pack(side="left", expand=True, padx=8, pady=10)
        ctk.CTkButton(
            alternatives_buttons_frame,
            text="Editar Alt",
            command=self._edit_alternative,
            fg_color="white",
            text_color="#333333",
            hover_color="#E8E8E8",
            border_color="#333333",
            border_width=2,
            corner_radius=20,
            font=ctk.CTkFont("Inter", 10, "bold"),
        ).pack(side="left", expand=True, padx=8, pady=10)
        ctk.CTkButton(
            alternatives_buttons_frame,
            text="Remover Alt",
            command=self._remove_alternative,
            fg_color="white",
            text_color="#D32F2F",
            hover_color="#FFEBEB",
            border_color="#D32F2F",
            border_width=2,
            corner_radius=20,
            font=ctk.CTkFont("Inter", 10, "bold"),
        ).pack(side="left", expand=True, padx=8, pady=10)

        self._clear_details_fields()
        self._load_layers_listbox()

    def _open_file(self):
        f_path = filedialog.askopenfilename(
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )
        if f_path:
            self.file_path = f_path
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    self.json_data = json.load(f)
                messagebox.showinfo("Sucesso", "Arquivo JSON carregado com sucesso!")
                self._load_layers_listbox()
                self._clear_details_fields()
                self.last_valid_selected_layer_index = None
                self.last_valid_selected_alternative_index = None
            except json.JSONDecodeError:
                messagebox.showerror("Erro", "Formato de arquivo JSON inválido.")
                self.json_data = {"Layers": []}
                self.file_path = None
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível abrir o arquivo: {e}")
                self.json_data = {"Layers": []}
                self.file_path = None

    def _save_file(self):
        if not self.file_path:
            self.file_path = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")],
            )
        if self.file_path:
            try:
                with open(self.file_path, "w", encoding="utf-8") as f:
                    json.dump(self.json_data, f, indent=4)
                messagebox.showinfo("Sucesso", "Arquivo JSON salvo com sucesso!")
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível salvar o arquivo: {e}")

    def _new_json(self):
        if messagebox.askyesno(
            "Novo JSON",
            "Deseja limpar os dados atuais e iniciar um novo JSON? As alterações não salvas serão perdidas.",
        ):
            self.json_data = {"Layers": []}
            self.file_path = None
            self._load_layers_listbox()
            self._clear_details_fields()
            self.last_valid_selected_layer_index = None
            self.last_valid_selected_alternative_index = None
            messagebox.showinfo("Novo JSON", "Novo documento JSON inicializado.")

    def _select_directory(self):
        """Abre uma caixa de diálogo para o usuário selecionar uma pasta principal."""
        directory_path = filedialog.askdirectory(
            parent=self.root, title="Selecione a Pasta Principal"
        )
        if directory_path:
            self.selected_directory_path = directory_path
            messagebox.showinfo(
                "Pasta Selecionada",
                f"Pasta principal selecionada:\n{self.selected_directory_path}",
            )
            print(f"Pasta selecionada: {self.selected_directory_path}")
        else:
            messagebox.showwarning(
                "Seleção Cancelada", "Nenhuma pasta foi selecionada."
            )

    def _load_layers_listbox(self):
        self.layers_listbox.delete(0, tk.END)
        for layer in self.json_data.get("Layers", []):
            self.layers_listbox.insert(tk.END, layer.get("Name", "Camada Sem Nome"))

    def _on_layer_select(self, event=None):
        selected_index_tuple = self.layers_listbox.curselection()
        if selected_index_tuple:
            selected_index = selected_index_tuple[0]
            self.last_valid_selected_layer_index = selected_index
            layer = self.json_data["Layers"][selected_index]
            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, layer.get("Name", ""))
            self.color_entry.delete(0, tk.END)
            self.color_entry.insert(0, layer.get("Color", ""))
            self.description_entry.delete(0, tk.END)
            self.description_entry.insert(0, layer.get("Description", ""))
            self._load_alternatives_listbox(layer.get("Alternatives", []))
            self.last_valid_selected_alternative_index = None
        else:
            if (
                self.last_valid_selected_layer_index is None
                or self.last_valid_selected_layer_index >= len(self.json_data["Layers"])
            ):
                self._clear_details_fields()
                self.last_valid_selected_layer_index = None
                self.last_valid_selected_alternative_index = None

    def _on_alternative_select(self, event=None):
        selected_index_tuple = self.alternatives_listbox.curselection()
        if selected_index_tuple:
            self.last_valid_selected_alternative_index = selected_index_tuple[0]
        else:
            self.last_valid_selected_alternative_index = None

    def _clear_details_fields(self):
        self.name_entry.delete(0, tk.END)
        self.color_entry.delete(0, tk.END)
        self.description_entry.delete(0, tk.END)
        self.alternatives_listbox.delete(0, tk.END)

    def _update_current_layer(self, event=None):
        selected_index = self._get_current_layer_index()
        if selected_index is not None and selected_index < len(
            self.json_data["Layers"]
        ):
            layer = self.json_data["Layers"][selected_index]

            layer["Name"] = self.name_entry.get()
            try:
                layer["Color"] = int(self.color_entry.get())
            except ValueError:
                layer["Color"] = self.color_entry.get()
            layer["Description"] = self.description_entry.get()

            self.layers_listbox.delete(selected_index)
            self.layers_listbox.insert(
                selected_index, layer.get("Name", "Camada Sem Nome")
            )
            self.layers_listbox.select_set(selected_index)
            self.layers_listbox.activate(selected_index)
            self.last_valid_selected_layer_index = selected_index
        else:
            messagebox.showwarning(
                "Erro", "Nenhuma camada selecionada para atualização."
            )

    def _load_alternatives_listbox(self, alternatives):
        self.alternatives_listbox.delete(0, tk.END)
        for alt in alternatives:
            self.alternatives_listbox.insert(tk.END, alt)
        self.last_valid_selected_alternative_index = None

    def _get_current_layer_index(self):
        selected_index_tuple = self.layers_listbox.curselection()
        if selected_index_tuple:
            self.last_valid_selected_layer_index = selected_index_tuple[0]
            return selected_index_tuple[0]
        elif (
            self.last_valid_selected_layer_index is not None
            and self.last_valid_selected_layer_index < len(self.json_data["Layers"])
        ):
            self.layers_listbox.select_set(self.last_valid_selected_layer_index)
            self.layers_listbox.activate(self.last_valid_selected_layer_index)
            return self.last_valid_selected_layer_index
        return None

    def _get_current_alternative_index(self):
        selected_index_tuple = self.alternatives_listbox.curselection()
        if selected_index_tuple:
            self.last_valid_selected_alternative_index = selected_index_tuple[0]
            return selected_index_tuple[0]
        elif (
            self.last_valid_selected_alternative_index is not None
            and self._get_current_layer_index() is not None
            and self.last_valid_selected_alternative_index
            < len(
                self.json_data["Layers"][self._get_current_layer_index()].get(
                    "Alternatives", []
                )
            )
        ):
            self.alternatives_listbox.select_set(
                self.last_valid_selected_alternative_index
            )
            self.alternatives_listbox.activate(
                self.last_valid_selected_alternative_index
            )
            return self.last_valid_selected_alternative_index
        return None

    def _add_layer(self):
        selected_layer_index = self._get_current_layer_index()
        if selected_layer_index is not None:
            new_layer_name = simpledialog.askstring(
                "Adicionar Camada",
                "Digite o nome para a nova camada:",
                parent=self.root,
            )
        else:
            new_layer_name = simpledialog.askstring(
                "Adicionar Camada",
                "Digite o nome para a nova camada:",
                parent=self.root,
            )

        if new_layer_name:
            new_layer = {
                "Name": new_layer_name,
                "Color": 0,
                "Description": "",
                "Alternatives": [],
            }
            self.json_data["Layers"].append(new_layer)
            self._load_layers_listbox()
            new_index = len(self.json_data["Layers"]) - 1
            self.layers_listbox.select_set(new_index)
            self.layers_listbox.activate(new_index)
            self.last_valid_selected_layer_index = new_index
            self._on_layer_select()

    def _remove_layer(self):
        selected_index = self._get_current_layer_index()
        if selected_index is not None:
            layer_name = self.json_data["Layers"][selected_index].get(
                "Name", "Camada Sem Nome"
            )
            if messagebox.askyesno(
                "Remover Camada",
                f"Tem certeza que deseja remover '{layer_name}'?",
                parent=self.root,
            ):
                del self.json_data["Layers"][selected_index]
                self._load_layers_listbox()
                self._clear_details_fields()
                self.last_valid_selected_layer_index = None
                self.last_valid_selected_alternative_index = None
                if len(self.json_data["Layers"]) > 0:
                    new_selection_index = min(
                        selected_index, len(self.json_data["Layers"]) - 1
                    )
                    self.layers_listbox.select_set(new_selection_index)
                    self.layers_listbox.activate(new_selection_index)
                    self.last_valid_selected_layer_index = new_selection_index
                    self._on_layer_select()
        else:
            messagebox.showwarning(
                "Erro de Seleção",
                "Por favor, selecione uma camada para remover.",
                parent=self.root,
            )

    def _add_alternative(self):
        selected_layer_index = self._get_current_layer_index()
        if selected_layer_index is not None:
            layer = self.json_data["Layers"][selected_layer_index]
            new_alt = simpledialog.askstring(
                "Adicionar Alternativa", "Digite a nova alternativa:", parent=self.root
            )
            if new_alt:
                layer["Alternatives"].append(new_alt)
                self._load_alternatives_listbox(layer["Alternatives"])
                self.alternatives_listbox.select_set(tk.END)
                self.alternatives_listbox.activate(tk.END)
                self.last_valid_selected_alternative_index = (
                    len(layer["Alternatives"]) - 1
                )
        else:
            messagebox.showwarning(
                "Erro de Seleção",
                "Por favor, selecione uma camada primeiro na lista da esquerda.",
                parent=self.root,
            )

    def _edit_alternative(self):
        selected_layer_index = self._get_current_layer_index()
        selected_alt_index = self._get_current_alternative_index()

        if selected_layer_index is None:
            messagebox.showwarning(
                "Erro de Seleção",
                "Por favor, selecione uma camada primeiro na lista da esquerda.",
                parent=self.root,
            )
            return
        if selected_alt_index is None:
            messagebox.showwarning(
                "Erro de Seleção",
                "Por favor, selecione uma alternativa na lista de alternativas da direita.",
                parent=self.root,
            )
            return

        layer = self.json_data["Layers"][selected_layer_index]
        current_alt = layer["Alternatives"][selected_alt_index]

        edited_alt = simpledialog.askstring(
            "Editar Alternativa",
            "Editar alternativa:",
            initialvalue=current_alt,
            parent=self.root,
        )
        if edited_alt is not None:
            layer["Alternatives"][selected_alt_index] = edited_alt
            self._load_alternatives_listbox(layer["Alternatives"])
            self.alternatives_listbox.select_set(selected_alt_index)
            self.alternatives_listbox.activate(selected_alt_index)
            self.last_valid_selected_alternative_index = selected_alt_index

    def _remove_alternative(self):
        selected_layer_index = self._get_current_layer_index()
        selected_alt_index = self._get_current_alternative_index()

        if selected_layer_index is None:
            messagebox.showwarning(
                "Erro de Seleção",
                "Por favor, selecione uma camada primeiro na lista da esquerda.",
                parent=self.root,
            )
            return
        if selected_alt_index is None:
            messagebox.showwarning(
                "Erro de Seleção",
                "Por favor, selecione uma alternativa na lista de alternativas da direita.",
                parent=self.root,
            )
            return

        layer = self.json_data["Layers"][selected_layer_index]
        alt_to_remove = layer["Alternatives"][selected_alt_index]

        if messagebox.askyesno(
            "Remover Alternativa",
            f"Tem certeza que deseja remover '{alt_to_remove}'?",
            parent=self.root,
        ):
            del layer["Alternatives"][selected_alt_index]
            self._load_alternatives_listbox(layer["Alternatives"])
            self.last_valid_selected_alternative_index = None
            if len(layer["Alternatives"]) > 0:
                new_selection_index = min(
                    selected_alt_index, len(layer["Alternatives"]) - 1
                )
                self.alternatives_listbox.select_set(new_selection_index)
                self.alternatives_listbox.activate(new_selection_index)
                self.last_valid_selected_alternative_index = new_selection_index
