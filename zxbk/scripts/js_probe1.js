(function(){
  var o = {};
  o.cc = typeof cc;
  o.settings = (typeof window._CCSettings !== 'undefined') ? Object.keys(window._CCSettings) : 'undef';
  o.bvers = (window._CCSettings && window._CCSettings.bundleVers) ? window._CCSettings.bundleVers : 'none';
  if (typeof cc !== 'undefined' && cc.assetManager) {
    o.am = Object.keys(cc.assetManager);
    var bl = [];
    try { cc.assetManager.bundles.forEach(function(b, k){ bl.push(k + ':' + (b.getDirWithPath ? 'ok' : 'x')); }); } catch(e) { bl = ['err ' + e]; }
    o.bundles = bl;
  }
  o.urls = performance.getEntriesByType('resource').map(function(e){return e.name;}).filter(function(u){return u.indexOf('czbanbantong') > -1 || u.indexOf('youxuegaoshou') > -1;}).length;
  o.sample = performance.getEntriesByType('resource').map(function(e){return e.name;}).slice(-25);
  return JSON.stringify(o);
})()
