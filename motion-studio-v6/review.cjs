'use strict';
process.chdir(__dirname);
const {refresh,resolve}=require('./finish.cjs');
refresh(resolve(process.argv[2]||null));
