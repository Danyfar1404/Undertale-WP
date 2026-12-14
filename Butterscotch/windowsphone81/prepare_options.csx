using System;
using UndertaleModLib;
using UndertaleModLib.Models;
using UndertaleModLib.Compiler;
EnsureDataLoaded();
UndertaleGameObject controls=null;
foreach(var obj in Data.GameObjects) if(obj.Name.Content=="obj_wp_controls") controls=obj;
if(controls==null) throw new Exception("Expected the existing phone controls object.");
var group=new CodeImportGroup(Data) { MainThreadAction=MainThreadAction };
group.QueueReplace(controls.EventHandlerFor(EventType.Create,Data).Name.Content,
    "if (instance_number(obj_wp_controls)>1) instance_destroy();");
group.QueueReplace(controls.EventHandlerFor(EventType.Step,EventSubtypeStep.Step,Data).Name.Content,"exit;");
group.QueueReplace(controls.EventHandlerFor(EventType.Draw,EventSubtypeDraw.DrawGUI,Data).Name.Content,"exit;");
group.QueueReplace(controls.EventHandlerFor(EventType.Destroy,Data).Name.Content,"exit;");
group.Import();
ScriptMessage("Native configurable controls enabled; original game scripts preserved.");
