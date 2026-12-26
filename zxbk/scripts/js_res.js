(function(){
  var es = performance.getEntriesByType('resource').map(function(e){return e.name+' '+Math.round(e.transferSize||0);});
  return JSON.stringify({n: es.length, urls: es});
})()
