from django import forms
from .models import (
    Protocolo, Ambito, Estandar, ElementoMedible, ElementoMedibleProcedimiento,
    Indicador, EvaluacionIndicador
)


class ProtocoloForm(forms.ModelForm):
    """Formulario para cargar/editar protocolos"""
    
    # Nuevo campo para seleccionar procedimiento (3.3.1, 3.3.2, ... 3.3.6)
    procedimiento = forms.ModelChoiceField(
        queryset=ElementoMedibleProcedimiento.objects.none(),
        required=False,
        label="Número de Procedimiento",
        help_text="Selecciona el procedimiento específico (1-6) del elemento medible",
        widget=forms.Select(attrs={
            'class': 'form-control',
            'required': False,
            'id': 'id_procedimiento'
        })
    )
    
    class Meta:
        model = Protocolo
        fields = ['titulo', 'descripcion', 'archivo', 'archivo_indicadores', 'formato', 'ambito', 'estandar', 'elemento_medible', 'procedimiento', 'fecha_vigencia', 'activo']
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Protocolo de atención ambulatoria',
                'required': True
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Descripción breve del protocolo',
                'rows': 4
            }),
            'archivo': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.xlsx,.xls',
                'required': True
            }),
            'archivo_indicadores': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.xlsx,.xls,.txt,.ppt,.pptx',
                'required': False
            }),
            'formato': forms.Select(attrs={
                'class': 'form-control',
                'required': False
            }),
            'ambito': forms.Select(attrs={
                'class': 'form-control',
                'required': False,
                'id': 'id_ambito'
            }),
            'estandar': forms.Select(attrs={
                'class': 'form-control',
                'required': False,
                'id': 'id_estandar'
            }),
            'elemento_medible': forms.Select(attrs={
                'class': 'form-control',
                'required': False,
                'id': 'id_elemento_medible'
            }),
            'procedimiento': forms.Select(attrs={
                'class': 'form-control',
                'required': False,
                'id': 'id_procedimiento'
            }),
            'fecha_vigencia': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'required': False
            }, format='%Y-%m-%d'),
            'activo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
    
    def __init__(self, *args, hospital=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.hospital = hospital
        
        # Si estamos editando (instance.pk existe), hacer archivo opcional
        if self.instance and self.instance.pk:
            self.fields['archivo'].required = False
            self.fields['archivo'].widget.attrs['required'] = False
            self.fields['archivo'].help_text = "Deixa vacío si no deseas cambiar el archivo"
        
        # Filtrar ámbitos por hospital
        if hospital:
            self.fields['ambito'].queryset = Ambito.objects.filter(hospital=hospital) | Ambito.objects.filter(hospital__isnull=True)
            self.fields['ambito'].label = "Ámbito"
        else:
            self.fields['ambito'].queryset = Ambito.objects.all()
        
        # Cargar estándares basándose en el ámbito seleccionado
        ambito_id = None
        
        # En POST: obtener el ambito_id de los datos del formulario
        if self.data and 'ambito' in self.data:
            ambito_id = self.data.get('ambito')
        # En GET (edición): obtener del objeto bound (si existe)
        elif self.instance and self.instance.pk and self.instance.ambito_id:
            ambito_id = self.instance.ambito_id
        
        if ambito_id:
            try:
                ambito = Ambito.objects.get(id=ambito_id)
                self.fields['estandar'].queryset = Estandar.objects.filter(ambito=ambito).order_by('codigo')
            except Ambito.DoesNotExist:
                self.fields['estandar'].queryset = Estandar.objects.none()
        else:
            # Si no hay ámbito seleccionado: dejar vacío (el JavaScript se encargará de cargar al seleccionar)
            self.fields['estandar'].queryset = Estandar.objects.none()
        
        self.fields['estandar'].label = "Característica/Estándar (1.1, 2.1, etc.)"
        
        # Cargar elementos medibles basándose en el estándar seleccionado
        estandar_id = None
        
        # En POST: obtener el estandar_id de los datos del formulario
        if self.data and 'estandar' in self.data:
            estandar_id = self.data.get('estandar')
        # En GET (edición): obtener del objeto bound (si existe)
        elif self.instance and self.instance.pk and self.instance.estandar_id:
            estandar_id = self.instance.estandar_id
        
        if estandar_id:
            try:
                estandar = Estandar.objects.get(id=estandar_id)
                self.fields['elemento_medible'].queryset = ElementoMedible.objects.filter(estandar=estandar).order_by('orden')
            except Estandar.DoesNotExist:
                self.fields['elemento_medible'].queryset = ElementoMedible.objects.none()
        else:
            # Si no hay estándar seleccionado, no mostrar elementos medibles
            self.fields['elemento_medible'].queryset = ElementoMedible.objects.none()
        
        self.fields['elemento_medible'].label = "Elemento Medible (opcional)"
        self.fields['elemento_medible'].help_text = "Selecciona un elemento específico si el protocolo aplica solo a una sub-característica"
        
        # ==================== NUEVO: CARGAR PROCEDIMIENTOS ====================
        # Cargar procedimientos basándose en el elemento medible seleccionado
        elemento_medible_id = None
        
        # En POST: obtener el elemento_medible_id de los datos del formulario
        if self.data and 'elemento_medible' in self.data:
            elemento_medible_id = self.data.get('elemento_medible')
        # En GET (edición): obtener del objeto bound (si existe)
        elif self.instance and self.instance.pk and self.instance.elemento_medible_id:
            elemento_medible_id = self.instance.elemento_medible_id
        
        if elemento_medible_id:
            try:
                elemento_medible = ElementoMedible.objects.get(id=elemento_medible_id)
                # Filtrar procedimientos que sean activos y del elemento medible seleccionado
                self.fields['procedimiento'].queryset = ElementoMedibleProcedimiento.objects.filter(
                    elemento_medible=elemento_medible,
                    activo=True
                ).order_by('numero_procedimiento')
                self.fields['procedimiento'].label = f"Procedimiento de {elemento_medible.get_codigo_elemento()}"
            except ElementoMedible.DoesNotExist:
                self.fields['procedimiento'].queryset = ElementoMedibleProcedimiento.objects.none()
        else:
            # Si no hay elemento medible seleccionado, no mostrar procedimientos
            self.fields['procedimiento'].queryset = ElementoMedibleProcedimiento.objects.none()
    
    def clean_archivo(self):
        archivo = self.cleaned_data.get('archivo')
        if archivo:
            # Validar tamaño (máximo 50MB)
            if archivo.size > 50 * 1024 * 1024:
                raise forms.ValidationError("El archivo no puede exceder 50MB")
            
            # Validar extensión
            extensiones_permitidas = ['pdf', 'doc', 'docx', 'xlsx', 'xls', 'txt', 'ppt', 'pptx']
            nombre = archivo.name.lower()
            ext = nombre.split('.')[-1]
            if ext not in extensiones_permitidas:
                raise forms.ValidationError(f"Extensión .{ext} no permitida. Formatos soportados: {', '.join(extensiones_permitidas)}")
        
        return archivo
    
    def save(self, commit=True):
        """
        Preserve fecha_vigencia si no fue modificada durante la edición
        """
        instance = super().save(commit=False)
        
        # Si se está editando y la fecha está vacía, mantener la fecha original
        if self.instance and self.instance.pk and not instance.fecha_vigencia:
            instance.fecha_vigencia = self.instance.fecha_vigencia
        
        if commit:
            instance.save()
        
        return instance


# ==================== FORMULARIOS INDICADORES ====================

class IndicadorForm(forms.ModelForm):
    """Formulario simplificado para crear/editar indicadores cuantitativos"""
    
    class Meta:
        model = Indicador
        fields = [
            'protocolo', 'nombre', 'descripcion', 'estandar', 
            'formula_numerador', 'formula_denominador',
            'umbral_cumplimiento', 'periodicidad', 'activo'
        ]
        widgets = {
            'protocolo': forms.Select(attrs={
                'class': 'form-control',
                'id': 'id_protocolo'
            }),
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Identificación del Paciente',
                'maxlength': '200'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Descripción del indicador (opcional)'
            }),
            'estandar': forms.Select(attrs={
                'class': 'form-control'
            }),
            'formula_numerador': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Pacientes identificados correctamente',
                'maxlength': '200'
            }),
            'formula_denominador': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Total de pacientes',
                'maxlength': '200'
            }),
            'umbral_cumplimiento': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': '90.00'
            }),
            'periodicidad': forms.Select(attrs={
                'class': 'form-control'
            }),
            'activo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
    
    def __init__(self, *args, **kwargs):
        """Inicializar el formulario"""
        super().__init__(*args, **kwargs)
        self.fields['descripcion'].required = False  # Descripción es opcional
        self.fields['protocolo'].required = False  # Protocolo es opcional
        self.fields['protocolo'].help_text = 'Selecciona un protocolo para auto-completar el nombre y estándar'
        self.fields['protocolo'].queryset = Protocolo.objects.none()  # Queryset vacío inicialmente - se filtra en la vista




class EvaluacionIndicadorForm(forms.ModelForm):
    """Formulario para registrar evaluaciones de indicadores"""
    
    class Meta:
        model = EvaluacionIndicador
        fields = [
            'hospital', 'fecha_evaluacion', 'numerador', 'denominador',
            'observaciones', 'evidencias'
        ]
        widgets = {
            'hospital': forms.Select(attrs={
                'class': 'form-control'
            }),
            'fecha_evaluacion': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }, format='%Y-%m-%d'),
            'numerador': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Cantidad observada conforme a criterio',
                'min': '0'
            }),
            'denominador': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Cantidad total evaluada',
                'min': '1'
            }),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Observaciones o comentarios'
            }),
            'evidencias': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.jpg,.jpeg,.png,.doc,.docx'
            })
        }
    
    def clean(self):
        cleaned_data = super().clean()
        numerador = cleaned_data.get('numerador')
        denominador = cleaned_data.get('denominador')
        
        # Validar que el numerador no sea mayor al denominador
        if numerador is not None and denominador is not None:
            if numerador > denominador:
                raise forms.ValidationError(
                    "El numerador no puede ser mayor al denominador"
                )
        
        return cleaned_data
