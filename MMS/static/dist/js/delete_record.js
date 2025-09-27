function delete_record(modelobj,id,msg){
    const modelId = id
    const model = modelobj
    console.log(model,modelId)
    if(confirm(msg)){
        console.log(id,model)
        $.ajax({
            type: 'POST',
            url: 'delete_record',  // Adjust to your endpoint
            data: {
                modelId: modelId,
                model: model,
                csrfmiddlewaretoken: '{{ csrf_token }}'  // Include CSRF token if CSRF protection is enabled
            },
        })
        .done(function(response){console.log(response);alert('حذف شو !!!');location.reload()})
        .fail(function(response){console.log(response)})
    }
}

