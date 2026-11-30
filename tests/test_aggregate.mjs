import assert from 'node:assert/strict';
import {aggregateLocal} from '../usage-dashboard/aggregate.js';
const empty={calls:0,completed:0,failed:0,running:0,accepted:0,revised:0,rejected:0,inputTokens:0,outputTokens:0,totalTokens:0,measuredCalls:0,averageSeconds:null};
assert.deepEqual(aggregateLocal(),empty);assert.deepEqual(aggregateLocal(null),empty);
const events=[{status:'completed',outcome:'accepted',input:20,output:10,total:30,elapsed:4},{status:'failed',outcome:'failed',input:null,output:null,total:null,elapsed:9},{status:'completed',outcome:'revised',input:2,output:3,total:5,elapsed:6},{status:'running',outcome:'pending review'},{status:'completed',outcome:'rejected',input:-1,output:NaN,total:Infinity,elapsed:null},{status:'completed',input:900,output:900,total:1800,elapsed:99,source:'setup evaluation'}];
const copy=structuredClone(events);assert.deepEqual(aggregateLocal(events),{calls:5,completed:3,failed:1,running:1,accepted:1,revised:1,rejected:1,inputTokens:22,outputTokens:13,totalTokens:35,measuredCalls:2,averageSeconds:5});assert.deepEqual(events,copy);
assert.equal(aggregateLocal([{status:'completed',elapsed:0,input:0,output:0,total:0}]).measuredCalls,1);
assert.equal(aggregateLocal([{status:'completed',elapsed:0}]).averageSeconds,0);
console.log('Aggregation checks passed.');
