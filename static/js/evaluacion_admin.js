(function(){
    function byId(id){return document.getElementById(id)}
    function makeTextarea(name, value, label){
        var wrapper = document.createElement('div');
        wrapper.className = 'form-row';
        var lab = document.createElement('label');
        lab.innerText = label || name;
        lab.htmlFor = name;
        var ta = document.createElement('textarea');
        ta.name = name;
        ta.id = name;
        ta.rows = 2;
        ta.style.width = '520px';
        ta.value = value || '';
        wrapper.appendChild(lab);
        wrapper.appendChild(ta);
        return wrapper;
    }

    function insertAfter(newNode, referenceNode) {
        referenceNode.parentNode.insertBefore(newNode, referenceNode.nextSibling);
    }

    function setup(){
        var estSelect = byId('id_estandar');
        if(!estSelect) return;
        // container to hold dynamic elementos
        var container = document.createElement('div');
        container.id = 'id_est_elements_container';
        container.style.marginTop = '12px';
        // insert after estandar row
        var estRow = estSelect.closest('.form-row') || estSelect.parentNode;
        insertAfter(container, estRow);

        estSelect.addEventListener('change', function(){
            var val = estSelect.value;
            if(!val) return;
            fetch('/admin/api/estandar_elements/' + val + '/')
                .then(function(resp){ if(!resp.ok) throw Error(resp.status); return resp.json() })
                .then(function(data){
                    // clear
                    container.innerHTML = '';
                    if(!data || !data.boxes) return;
                    var title = document.createElement('div');
                    title.innerHTML = '<strong>Elementos medibles (editable aquí):</strong>';
                    container.appendChild(title);
                    data.items = data.items || [];
                    for(var i=0;i<data.boxes;i++){
                        var name = 'est_elem_' + i;
                        var valtxt = data.items[i] || '';
                        var label = 'Elemento ' + (i+1);
                        var ta = makeTextarea(name, valtxt, label);
                        container.appendChild(ta);
                    }
                })
                .catch(function(err){
                    console.error('Error fetching estandar elements', err);
                });
        });

        // trigger initial load if value present
        if(estSelect.value){
            var ev = new Event('change'); estSelect.dispatchEvent(ev);
        }
    }

    // wait for DOM
    if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', setup);
    else setup();
})();
