const selectPositive = document.getElementById("selectionpositive");
const TextareaPositive = document.getElementById("textareapositive")


if(selectPositive && TextareaPositive){
    selectPositive.addEventListener("change" , function(){
        TextareaPositive.value = this.value;
    });
}


const selectNegative = document.getElementById("selectionnegative")
const TextareaNegative = document.getElementById("textareanegative")


if (selectNegative && TextareaNegative){
    selectNegative.addEventListener( "change"  , function(){
        TextareaNegative.value = this.value;
    
    });


}

