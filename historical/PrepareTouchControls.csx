// Experimental preparation for a GameMaker Windows Phone runner.
// Run with UndertaleModCli 0.9.2.0. Does not produce an ARM executable.
using System;
using System.Linq;
using UndertaleModLib;
using UndertaleModLib.Models;
using UndertaleModLib.Compiler;

EnsureDataLoaded();
if (Data.GeneralInfo.BytecodeVersion != 16 ||
    !Data.GeneralInfo.DisplayName.Content.Equals("UNDERTALE", StringComparison.OrdinalIgnoreCase))
    throw new Exception("Expected the Undertale bytecode-16 data file.");
if (Data.GameObjects.Any(o => o.Name.Content == "obj_wp_controls"))
    throw new Exception("Touch controls are already present. Start from the original file.");

var controls = new UndertaleGameObject
{
    Name = Data.Strings.MakeString("obj_wp_controls"),
    Visible = true,
    Persistent = true,
    Depth = -1000000
};
Data.GameObjects.Add(controls);

var group = new CodeImportGroup(Data) { MainThreadAction = MainThreadAction };
var create = controls.EventHandlerFor(EventType.Create, Data);
var step = controls.EventHandlerFor(EventType.Step, EventSubtypeStep.Step, Data);
var draw = controls.EventHandlerFor(EventType.Draw, EventSubtypeDraw.DrawGUI, Data);
var destroy = controls.EventHandlerFor(EventType.Destroy, Data);

group.QueueReplace(create.Name.Content, @"
if (instance_number(obj_wp_controls) > 1) { instance_destroy(); exit; }
wp_w = -1;
wp_h = -1;
wp_count = 8;
wp_keys[0] = 37; wp_keys[1] = 38; wp_keys[2] = 39; wp_keys[3] = 40;
wp_keys[4] = 90; wp_keys[5] = 88; wp_keys[6] = 67; wp_keys[7] = 13;
wp_labels[0] = ""<""; wp_labels[1] = ""^"";
wp_labels[2] = "">""; wp_labels[3] = ""v"";
wp_labels[4] = ""Z""; wp_labels[5] = ""X"";
wp_labels[6] = ""C""; wp_labels[7] = ""ENTER"";
wp_x[0] = 8; wp_y[0] = 364;
wp_x[1] = 64; wp_y[1] = 308;
wp_x[2] = 120; wp_y[2] = 364;
wp_x[3] = 64; wp_y[3] = 420;
wp_x[4] = 574; wp_y[4] = 414;
wp_x[5] = 514; wp_y[5] = 354;
wp_x[6] = 574; wp_y[6] = 294;
wp_x[7] = 556; wp_y[7] = 8;
for (var i = 0; i < wp_count; i += 1) { wp_ids[i] = -1; }
// Glyphs use lines so drawing controls does not change the game's font state.
wp_segments[0] = 2;
wp_glyph0[0,0] = 34;
wp_glyph1[0,0] = 12;
wp_glyph2[0,0] = 18;
wp_glyph3[0,0] = 26;
wp_glyph0[0,1] = 18;
wp_glyph1[0,1] = 26;
wp_glyph2[0,1] = 34;
wp_glyph3[0,1] = 40;
wp_segments[1] = 2;
wp_glyph0[1,0] = 12;
wp_glyph1[1,0] = 34;
wp_glyph2[1,0] = 26;
wp_glyph3[1,0] = 18;
wp_glyph0[1,1] = 26;
wp_glyph1[1,1] = 18;
wp_glyph2[1,1] = 40;
wp_glyph3[1,1] = 34;
wp_segments[2] = 2;
wp_glyph0[2,0] = 18;
wp_glyph1[2,0] = 12;
wp_glyph2[2,0] = 34;
wp_glyph3[2,0] = 26;
wp_glyph0[2,1] = 34;
wp_glyph1[2,1] = 26;
wp_glyph2[2,1] = 18;
wp_glyph3[2,1] = 40;
wp_segments[3] = 2;
wp_glyph0[3,0] = 12;
wp_glyph1[3,0] = 18;
wp_glyph2[3,0] = 26;
wp_glyph3[3,0] = 34;
wp_glyph0[3,1] = 26;
wp_glyph1[3,1] = 34;
wp_glyph2[3,1] = 40;
wp_glyph3[3,1] = 18;
wp_segments[4] = 3;
wp_glyph0[4,0] = 14;
wp_glyph1[4,0] = 14;
wp_glyph2[4,0] = 38;
wp_glyph3[4,0] = 14;
wp_glyph0[4,1] = 38;
wp_glyph1[4,1] = 14;
wp_glyph2[4,1] = 14;
wp_glyph3[4,1] = 38;
wp_glyph0[4,2] = 14;
wp_glyph1[4,2] = 38;
wp_glyph2[4,2] = 38;
wp_glyph3[4,2] = 38;
wp_segments[5] = 2;
wp_glyph0[5,0] = 14;
wp_glyph1[5,0] = 14;
wp_glyph2[5,0] = 38;
wp_glyph3[5,0] = 38;
wp_glyph0[5,1] = 38;
wp_glyph1[5,1] = 14;
wp_glyph2[5,1] = 14;
wp_glyph3[5,1] = 38;
wp_segments[6] = 3;
wp_glyph0[6,0] = 38;
wp_glyph1[6,0] = 14;
wp_glyph2[6,0] = 14;
wp_glyph3[6,0] = 14;
wp_glyph0[6,1] = 14;
wp_glyph1[6,1] = 14;
wp_glyph2[6,1] = 14;
wp_glyph3[6,1] = 38;
wp_glyph0[6,2] = 14;
wp_glyph1[6,2] = 38;
wp_glyph2[6,2] = 38;
wp_glyph3[6,2] = 38;
wp_segments[7] = 4;
wp_glyph0[7,0] = 56;
wp_glyph1[7,0] = 14;
wp_glyph2[7,0] = 56;
wp_glyph3[7,0] = 28;
wp_glyph0[7,1] = 56;
wp_glyph1[7,1] = 28;
wp_glyph2[7,1] = 20;
wp_glyph3[7,1] = 28;
wp_glyph0[7,2] = 20;
wp_glyph1[7,2] = 28;
wp_glyph2[7,2] = 30;
wp_glyph3[7,2] = 18;
wp_glyph0[7,3] = 20;
wp_glyph1[7,3] = 28;
wp_glyph2[7,3] = 30;
wp_glyph3[7,3] = 38;
");

// virtual_key_add lets the native mobile runner handle multiple fingers and
// key press/release timing, rather than synthesising keyboard events in Step.
group.QueueReplace(step.Name.Content, @"
var gw = display_get_gui_width();
var gh = display_get_gui_height();
if (gw > 0 && gh > 0 && (gw != wp_w || gh != wp_h))
{
    wp_w = gw; wp_h = gh;
    for (var i = 0; i < wp_count; i += 1)
    {
        if (wp_ids[i] >= 0) { virtual_key_delete(wp_ids[i]); }
        var bw = 52;
        if (i == 7) { bw = 76; }
        wp_ids[i] = virtual_key_add(wp_x[i] * gw / 640,
            wp_y[i] * gh / 480, bw * gw / 640, 52 * gh / 480, wp_keys[i]);
    }
}
");

group.QueueReplace(draw.Name.Content, @"
var gw = display_get_gui_width();
var gh = display_get_gui_height();
var oldalpha = draw_get_alpha();
var oldcolor = draw_get_color();
for (var i = 0; i < wp_count; i += 1)
{
    var bw = 52;
    if (i == 7) { bw = 76; }
    var bx = wp_x[i] * gw / 640;
    var by = wp_y[i] * gh / 480;
    var ex = (wp_x[i] + bw) * gw / 640;
    var ey = (wp_y[i] + 52) * gh / 480;
    draw_set_color(c_black);
    draw_set_alpha(0.35);
    if (keyboard_check(wp_keys[i])) { draw_set_color(c_gray); }
    draw_rectangle(bx, by, ex, ey, false);
    draw_set_alpha(0.65);
    draw_set_color(c_white);
    draw_rectangle(bx, by, ex, ey, true);
    for (var j = 0; j < wp_segments[i]; j += 1)
    {
        draw_line(bx + wp_glyph0[i,j] * gw / 640,
            by + wp_glyph1[i,j] * gh / 480,
            bx + wp_glyph2[i,j] * gw / 640,
            by + wp_glyph3[i,j] * gh / 480);
    }
}
draw_set_alpha(oldalpha);
draw_set_color(oldcolor);
");

group.QueueReplace(destroy.Name.Content, @"
// Duplicate instances terminate before registering keys.
if (variable_instance_exists(id, ""wp_count""))
{
    for (var i = 0; i < wp_count; i += 1)
    {
        if (wp_ids[i] >= 0) { virtual_key_delete(wp_ids[i]); }
    }
}
");

// RoomOrder is authoritative; Data.Rooms[0] need not be the startup room.
var firstRoom = Data.GeneralInfo.RoomOrder[0].Resource;
firstRoom.GameObjects.Insert(0, new UndertaleRoom.GameObject
{
    InstanceID = Data.GeneralInfo.LastObj++,
    ObjectDefinition = controls,
    X = 0,
    Y = 0
});

// Undertale's persistent timer is recreated following a restart. Recreate the
// controls with it too; Create rejects duplicates if the first-room instance
// is still present.
var timerCreate = Data.Code.FirstOrDefault(c => c.Name.Content == "gml_Object_obj_time_Create_0");
if (timerCreate != null)
    group.QueueAppend(timerCreate, "\ninstance_create(0, 0, obj_wp_controls);\n");

group.Import();
ScriptMessage("Compiled experimental touch controls: arrows, Z, X, C and Enter. ARM runner still required.");
