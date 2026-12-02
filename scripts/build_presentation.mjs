// Local editable fallback after the Spaces artifact service rejected initialization.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const runtime=process.env.CODEX_PROJECT_RUNTIME || path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies');
process.env.RUNTIME_NODE_MODULES=path.join(runtime,'node/node_modules');
const skill=path.join(process.env.USERPROFILE,'.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.11929/skills/presentations');
const {defineLayoutSlot,fillLayoutSlot,addSlideNumber}=await import(pathToFileURL(path.join(skill,'container_tools/native_layout_slots.mjs')).href);
const {makeSpeakerNotesParagraphs,finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const slides=JSON.parse(await fs.readFile(path.join(root,'project_work/results/presentation_content.json'),'utf8'));
const draft=path.join(root,'.presentation-draft');
await fs.mkdir(draft,{recursive:true});
await fs.mkdir(path.join(root,'output/presentation'),{recursive:true});
const presentation=Presentation.create({slideSize:{width:1280,height:720}});
const font='Arial',blue='#183B56',gray='#425466';
const master=presentation.masters.add('Academic body');
const layout=presentation.layouts.add('Research findings');
layout.setParentLayoutId(master.id);
const titleSlot=defineLayoutSlot(layout,{name:'Title',type:'title',index:0,
  position:{left:72,top:48,width:1136,height:62},style:{fontFamily:font,fontSize:'30pt',bold:true,color:blue}});
const subtitleSlot=defineLayoutSlot(layout,{name:'Subtitle',type:'subtitle',index:1,
  position:{left:72,top:120,width:1136,height:70},style:{fontFamily:font,fontSize:'18pt',color:gray}});
addSlideNumber(master,{position:{left:1160,top:672,width:56,height:24},
  style:{fontFamily:font,fontSize:'10pt',color:gray,alignment:'right',insets:0}});
function text(slide,name,value,x,y,w,h,size=20,bold=false,color=gray){
  const s=slide.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},
    fill:'none',line:{style:'solid',fill:'none',width:0}});
  s.text=value;s.text.style={fontFamily:font,fontSize:size+'pt',color,bold};return s;
}
for(let i=0;i<slides.length;i++){
  const content=slides[i];
  if(content.title.endsWith('.')||content.subtitle.endsWith('.'))throw new Error('Heading punctuation');
  const slide=i===0?presentation.slides.add():presentation.slides.add({layoutId:layout.id});
  slide.background.fill='#FFFFFF';
  if(i===0){
    text(slide,'Title','Election expectations\nand SPY options risk',72,175,1136,190,44,true,blue);
    text(slide,'Subtitle',content.subtitle,75,394,1130,90,23);
    text(slide,'Course',content.body[0],75,565,1100,42,18);
    const date=text(slide,'Date',content.body[1],75,612,1100,36,16);date.text.italic=true;
  }else{
    fillLayoutSlot(slide,titleSlot,content.title);fillLayoutSlot(slide,subtitleSlot,content.subtitle);
    let y=214;
    if(content.table){
      const values=[content.table.columns,...content.table.rows];
      const columns=values[0].length;
      const height=values.length*(i===4?49:52);
      const widths=i===4?[630,253,253]:Array(columns).fill(1136/columns);
      const table=slide.tables.add({rows:values.length,columns,left:72,top:y,width:1136,height,
        columnWidths:widths,values});
      table.cells.block({row:0,column:0,rowCount:values.length,columnCount:columns}).assign({
        textStyle:{fontFamily:font,fontSize:'17pt',color:gray},margins:{left:10,right:10,top:8,bottom:8}});
      for(let c=0;c<columns;c++){
        table.getCell(0,c).fill='#EFF3F6';table.getCell(0,c).text.bold=true;
      }
      table.borders.assign({style:'solid',fill:'#DDE4EA',width:.5});
      y+=height+30;
    }
    for(let n=0;n<(content.body||[]).length;n++){
      text(slide,'Explanation '+(n+1),content.body[n],77,y,1120,80,20);y+=84;
    }
    text(slide,'Source','Source: '+content.source,72,666,1080,35,9);
  }
  slide.speakerNotes.text=makeSpeakerNotesParagraphs({
    cues:[`${content.seconds} seconds. ${content.notes}`],sources:[content.source]});
}
for(let i=0;i<presentation.slides.items.length;i++){
  const image=await presentation.export({slide:presentation.slides.getItem(i),format:'png',scale:1});
  await fs.writeFile(path.join(draft,`slide-${i+1}.png`),new Uint8Array(await image.arrayBuffer()));
}
const candidate=path.join(draft,'candidate.pptx');
await(await PresentationFile.exportPptx(presentation)).save(candidate);
const delivered=path.join(root,'output/presentation/Election_Options_Slides.pptx');
await fs.mkdir(path.join(draft,'validated'),{recursive:true});
const buildId=Date.now();
const final=path.join(draft,'validated',`slides-${buildId}.pptx`);
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:final,
  pythonExecutable:path.join(runtime,'python/python.exe'),
  integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry'],
  requestedContentSlideCount:9,requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],
  fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,
  receiptPath:path.join(draft,`validation-${buildId}.json`)});
await fs.copyFile(final,delivered);
console.log(JSON.stringify({delivered,sha256:result.finalSha256,checks:'passed',slides:10}));
