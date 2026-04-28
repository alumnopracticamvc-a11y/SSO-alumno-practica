/**
 * Auto-completado automático de nombre y estándar cuando se selecciona protocolo
 * en el formulario de admin de Indicador
 */
document.addEventListener('DOMContentLoaded', function() {
    // Buscar los campos relevantes
    const protocoloInput = document.querySelector('[name="protocolo"]');
    const nombreInput = document.querySelector('[name="nombre"]');
    const estandarSelect = document.querySelector('[name="estandar"]');
    
    // Solo ejecutar si existen los campos
    if (!protocoloInput || !nombreInput) {
        return;
    }
    
    /**
     * Limpiar el nombre: si empieza con "Indicador " mantenerlo,
     * si no está lleno permitir que se llene automáticamente
     */
    function limpiarNombre() {
        if (nombreInput.value && !nombreInput.value.startsWith('Indicador ')) {
            return; // No limpiar nombres personalizados
        }
        return true;
    }
    
    /**
     * Actualizar nombre cuando se selecciona protocolo
     * Nota: El auto-completado real se hace en el método save() del modelo,
     * pero aquí mostramos una preview en el admin
     */
    function actualizarNombreDesdeProtocolo() {
        // Obtener el texto seleccionado en el protocolo
        let protocoloLabel = '';
        
        if (protocoloInput.type === 'text' && protocoloInput.value) {
            // Si es un raw_id_fields, buscar el select o input asociado
            const protocoloPopup = document.querySelector('[id*="protocolo_lookup"]');
            if (protocoloPopup) {
                const protocoloText = protocoloPopup.parentElement?.textContent || '';
                protocoloLabel = protocoloText.trim();
            }
            // Fallback: intentar obtener del atributo data
            else if (protocoloInput.dataset && protocoloInput.dataset.protocoloTitulo) {
                protocoloLabel = protocoloInput.dataset.protocoloTitulo;
            }
        }
        
        // Si ya hay un protocolo seleccionado y el nombre está vacío, actualizar
        if (protocoloInput.value && limpiarNombre()) {
            nombreInput.placeholder = 'Se auto-completará al guardar...';
            nombreInput.title = 'Este campo se auto-completará como "Indicador [nombre protocolo]" al guardar';
        }
    }
    
    /**
     * Evento: cuando cambia el protocolo, marcar que se debe actualizar nombre
     */
    if (protocoloInput.type === 'text') {
        // Para raw_id_fields (es un texto)
        protocoloInput.addEventListener('change', actualizarNombreDesdeProtocolo);
    }
    
    /**
     * Marcar el formulario cuando protocolo está seleccionado
     * para que el usuario sepa que el nombre se auto-completará
     */
    function marcarAutoCompletado() {
        if (protocoloInput.value) {
            nombreInput.style.backgroundColor = '#ffffcc';
            nombreInput.title = 'Este campo se auto-completará como "Indicador [nombre protocolo]" al guardar';
        } else {
            nombreInput.style.backgroundColor = '';
            nombreInput.title = '';
        }
    }
    
    // Marcar al cargar la página
    marcarAutoCompletado();
    
    // Marcar cuando cambia el protocolo
    protocoloInput.addEventListener('change', marcarAutoCompletado);
    
    // Ejecutar al cargar también
    actualizarNombreDesdeProtocolo();
});
