import {
  createWidget,
  widget,
  align,
  prop,
  show_level,
  data_type,
  edit_type,
} from '@zos/ui'

const NUM_0_9 = (prefix) => Array.from({ length: 10 }, (_, i) => `${prefix}${i}.png`)

const TIME_DIGITS = NUM_0_9('time/')
const SEC_DIGITS = NUM_0_9('time/s')
const DATE_DIGITS = NUM_0_9('date/')
const WEEK_TC = Array.from({ length: 7 }, (_, i) => `week/${i}.png`)
const DATA_DIGITS = NUM_0_9('data/')

// Custom edit_type ID for Readiness (Zepp OS API 3.0 data_type.READINESS)
const CUSTOM_EDIT_READINESS = 100001

// Fixed 10 candidate complications (strictly excluding ALTIMETER and STAND)
const CANDIDATE_DEFS = [
  {
    editType: edit_type.HEART,
    dataType: data_type.HEART,
    icon: 'icons/heart.png',
    label: 'labels/heart.png',
    previewV: 'edit/prev_v_heart.png',
    previewH: 'edit/prev_h_heart.png',
    unit: 'data/u_bpm.png',
    dot: null,
    negative: null,
  },
  {
    editType: edit_type.SPO2,
    dataType: data_type.SPO2,
    icon: 'icons/spo2.png',
    label: 'labels/spo2.png',
    previewV: 'edit/prev_v_spo2.png',
    previewH: 'edit/prev_h_spo2.png',
    unit: 'data/u_pct.png',
    dot: null,
    negative: null,
  },
  {
    editType: edit_type.STRESS,
    dataType: data_type.STRESS,
    icon: 'icons/stress.png',
    label: 'labels/stress.png',
    previewV: 'edit/prev_v_stress.png',
    previewH: 'edit/prev_h_stress.png',
    unit: null,
    dot: null,
    negative: null,
  },
  {
    editType: edit_type.BATTERY,
    dataType: data_type.BATTERY,
    icon: 'icons/battery.png',
    label: 'labels/battery.png',
    previewV: 'edit/prev_v_battery.png',
    previewH: 'edit/prev_h_battery.png',
    unit: 'data/u_pct.png',
    dot: null,
    negative: null,
  },
  {
    editType: CUSTOM_EDIT_READINESS,
    dataType: data_type.READINESS,
    icon: 'icons/readiness.png',
    label: 'labels/readiness.png',
    previewV: 'edit/prev_v_readiness.png',
    previewH: 'edit/prev_h_readiness.png',
    unit: 'data/u_fen.png',
    dot: null,
    negative: null,
    customTitle: {
      title_tc: '準備度',
      title_sc: '准备度',
      title_en: 'Readiness',
    },
  },
  {
    editType: edit_type.SLEEP,
    dataType: data_type.SLEEP,
    icon: 'icons/sleep.png',
    label: 'labels/sleep.png',
    previewV: 'edit/prev_v_sleep.png',
    previewH: 'edit/prev_h_sleep.png',
    unit: null,
    dot: 'data/colon.png',
    negative: null,
  },
  {
    editType: edit_type.PAI_WEEKLY,
    dataType: data_type.PAI_WEEKLY,
    icon: 'icons/pai.png',
    label: 'labels/pai.png',
    previewV: 'edit/prev_v_pai.png',
    previewH: 'edit/prev_h_pai.png',
    unit: null,
    dot: null,
    negative: null,
  },
  {
    editType: edit_type.WEATHER_CURRENT,
    dataType: data_type.WEATHER_CURRENT,
    icon: 'icons/weather.png',
    label: 'labels/weather.png',
    previewV: 'edit/prev_v_weather.png',
    previewH: 'edit/prev_h_weather.png',
    unit: 'data/u_degc.png',
    dot: null,
    negative: 'data/minus.png',
  },
  {
    editType: edit_type.CAL,
    dataType: data_type.CAL,
    icon: 'icons/cal.png',
    label: 'labels/cal.png',
    previewV: 'edit/prev_v_cal.png',
    previewH: 'edit/prev_h_cal.png',
    unit: 'data/u_kcal.png',
    dot: null,
    negative: null,
  },
  {
    editType: edit_type.DISTANCE,
    dataType: data_type.DISTANCE,
    icon: 'icons/distance.png',
    label: 'labels/distance.png',
    previewV: 'edit/prev_v_distance.png',
    previewH: 'edit/prev_h_distance.png',
    unit: 'data/u_km.png',
    dot: 'data/dot.png',
    negative: null,
  },
]

function buildOptionalTypes(mode) {
  return CANDIDATE_DEFS.map((item) => {
    const entry = {
      type: item.editType,
      preview: mode === 'h' ? item.previewH : item.previewV,
    }
    if (item.customTitle) {
      entry.title_tc = item.customTitle.title_tc
      entry.title_sc = item.customTitle.title_sc
      entry.title_en = item.customTitle.title_en
    }
    return entry
  })
}

const OPTIONAL_V = buildOptionalTypes('v')
const OPTIONAL_H = buildOptionalTypes('h')

const DEF_BY_EDIT_TYPE = {}
for (let i = 0; i < CANDIDATE_DEFS.length; i++) {
  DEF_BY_EDIT_TYPE[CANDIDATE_DEFS[i].editType] = CANDIDATE_DEFS[i]
}

// 3 bottom radial sectors (v) + 1 porthole bottom pill (h) = 4 customizable slots
const SLOTS = [
  { editId: 101, mode: 'v', x: 88,  y: 338, w: 96,  h: 76, defaultType: edit_type.HEART },
  { editId: 102, mode: 'v', x: 192, y: 366, w: 96,  h: 76, defaultType: edit_type.SPO2 },
  { editId: 103, mode: 'v', x: 296, y: 338, w: 96,  h: 76, defaultType: edit_type.STRESS },
  { editId: 104, mode: 'h', x: 170, y: 318, w: 140, h: 30, defaultType: edit_type.BATTERY },
]

function renderSlotComplication(slot, selectedEditType) {
  const NORMAL = show_level.ONLY_NORMAL
  const cfg = DEF_BY_EDIT_TYPE[selectedEditType] || DEF_BY_EDIT_TYPE[slot.defaultType]

  if (slot.mode === 'v') {
    // 1. Auto-synced vector icon
    createWidget(widget.IMG, {
      x: slot.x + 36,
      y: slot.y + 2,
      w: 24,
      h: 22,
      src: cfg.icon,
      show_level: NORMAL,
    })

    // 2. Auto-synced value + unit
    const textProps = {
      x: slot.x,
      y: slot.y + 26,
      w: slot.w,
      h: 28,
      font_array: DATA_DIGITS,
      h_space: 1,
      align_h: align.CENTER_H,
      invalid_image: 'data/invalid.png',
      type: cfg.dataType,
      show_level: NORMAL,
    }
    if (cfg.unit) {
      textProps.unit_tc = cfg.unit
      textProps.unit_sc = cfg.unit
      textProps.unit_en = cfg.unit
    }
    if (cfg.dot) textProps.dot_image = cfg.dot
    if (cfg.negative) textProps.negative_image = cfg.negative
    createWidget(widget.TEXT_IMG, textProps)

    // 3. Auto-synced Traditional Chinese label (68px wide, 100% inside inner bezel ring)
    createWidget(widget.IMG, {
      x: slot.x + 14,
      y: slot.y + 56,
      w: 68,
      h: 18,
      src: cfg.label,
      show_level: NORMAL,
    })

    // 4. Auto-synced click shortcut
    createWidget(widget.IMG_CLICK, {
      x: slot.x,
      y: slot.y,
      w: slot.w,
      h: slot.h,
      src: 'click_v.png',
      type: cfg.dataType,
      show_level: NORMAL,
    })
  } else {
    // Horizontal porthole bottom pill (Slot 4)
    createWidget(widget.IMG, {
      x: slot.x + 24,
      y: slot.y + 4,
      w: 24,
      h: 22,
      src: cfg.icon,
      show_level: NORMAL,
    })

    const textProps = {
      x: slot.x + 50,
      y: slot.y + 1,
      w: 84,
      h: 28,
      font_array: DATA_DIGITS,
      h_space: 1,
      align_h: align.LEFT,
      invalid_image: 'data/invalid.png',
      type: cfg.dataType,
      show_level: NORMAL,
    }
    if (cfg.unit) {
      textProps.unit_tc = cfg.unit
      textProps.unit_sc = cfg.unit
      textProps.unit_en = cfg.unit
    }
    if (cfg.dot) textProps.dot_image = cfg.dot
    if (cfg.negative) textProps.negative_image = cfg.negative
    createWidget(widget.TEXT_IMG, textProps)

    createWidget(widget.IMG_CLICK, {
      x: slot.x,
      y: slot.y,
      w: slot.w,
      h: slot.h,
      src: 'click_h.png',
      type: cfg.dataType,
      show_level: NORMAL,
    })
  }
}

WatchFace({
  onInit() {},

  build() {
    const NORMAL = show_level.ONLY_NORMAL
    const EDIT = show_level.ONLY_EDIT

    // 1. Neutral deep graphite structural dial & 60-sec tactical bezel
    createWidget(widget.IMG, {
      x: 0,
      y: 0,
      w: 480,
      h: 480,
      src: 'bg.png',
      show_level: NORMAL,
    })

    // 2. Independent split layers: Husky Fire-EMT hero, curved Battenburg light bars & porthole arcs
    createWidget(widget.IMG, {
      x: 131,
      y: 137,
      w: 218,
      h: 218,
      src: 'hero_husky.png',
      show_level: NORMAL,
    })

    createWidget(widget.IMG, {
      x: 22,
      y: 124,
      w: 96,
      h: 236,
      src: 'lightbar_left.png',
      show_level: NORMAL,
    })

    createWidget(widget.IMG, {
      x: 362,
      y: 124,
      w: 96,
      h: 236,
      src: 'lightbar_right.png',
      show_level: NORMAL,
    })

    createWidget(widget.IMG, {
      x: 118,
      y: 124,
      w: 244,
      h: 244,
      src: 'porthole_arcs.png',
      show_level: NORMAL,
    })

    // 3. Top Date (MM月DD日) & Traditional Chinese Weekday (週一..週日)
    createWidget(widget.IMG_DATE, {
      month_startX: 156,
      month_startY: 34,
      month_zero: 1,
      month_space: 1,
      month_en_array: DATE_DIGITS,
      month_sc_array: DATE_DIGITS,
      month_tc_array: DATE_DIGITS,
      month_unit_en: 'date/month.png',
      month_unit_sc: 'date/month.png',
      month_unit_tc: 'date/month.png',
      day_follow: 1,
      day_zero: 1,
      day_space: 1,
      day_en_array: DATE_DIGITS,
      day_sc_array: DATE_DIGITS,
      day_tc_array: DATE_DIGITS,
      day_unit_en: 'date/day.png',
      day_unit_sc: 'date/day.png',
      day_unit_tc: 'date/day.png',
      show_level: NORMAL,
    })

    createWidget(widget.IMG_WEEK, {
      x: 266,
      y: 34,
      week_en: WEEK_TC,
      week_sc: WEEK_TC,
      week_tc: WEEK_TC,
      show_level: NORMAL,
    })

    // 4. Giant Modern Geometric Bold Time (HH:MM + AM/PM + :SS)
    createWidget(widget.IMG, {
      x: 206,
      y: 60,
      w: 16,
      h: 62,
      src: 'time/colon.png',
      show_level: NORMAL,
    })

    createWidget(widget.IMG, {
      x: 320,
      y: 86,
      w: 10,
      h: 34,
      src: 'time/scolon.png',
      show_level: NORMAL,
    })

    createWidget(widget.IMG_TIME, {
      hour_startX: 114,
      hour_startY: 60,
      hour_zero: 1,
      hour_space: 2,
      hour_array: TIME_DIGITS,
      minute_startX: 224,
      minute_startY: 60,
      minute_zero: 1,
      minute_space: 2,
      minute_array: TIME_DIGITS,
      second_startX: 331,
      second_startY: 86,
      second_zero: 1,
      second_space: 1,
      second_array: SEC_DIGITS,
      am_x: 326,
      am_y: 62,
      am_sc_path: 'time/am.png',
      am_tc_path: 'time/am.png',
      am_en_path: 'time/am.png',
      pm_x: 326,
      pm_y: 62,
      pm_sc_path: 'time/pm.png',
      pm_tc_path: 'time/pm.png',
      pm_en_path: 'time/pm.png',
      show_level: NORMAL,
    })

    // 5. Edit-mode masks
    createWidget(widget.WATCHFACE_EDIT_MASK, {
      x: 0,
      y: 0,
      w: 480,
      h: 480,
      src: 'edit/mask100.png',
      show_level: EDIT,
    })

    createWidget(widget.WATCHFACE_EDIT_FG_MASK, {
      x: 0,
      y: 0,
      w: 480,
      h: 480,
      src: 'edit/mask70.png',
      show_level: EDIT,
    })

    // 6. Four customizable editable complication slots (10 fixed candidates each)
    for (let i = 0; i < SLOTS.length; i++) {
      const slot = SLOTS[i]
      const isH = slot.mode === 'h'
      const editGroup = createWidget(widget.WATCHFACE_EDIT_GROUP, {
        edit_id: slot.editId,
        x: slot.x,
        y: slot.y,
        w: slot.w,
        h: slot.h,
        select_image: isH ? 'edit/sel_h.png' : 'edit/sel_v.png',
        un_select_image: isH ? 'edit/unsel_h.png' : 'edit/unsel_v.png',
        default_type: slot.defaultType,
        optional_types: isH ? OPTIONAL_H : OPTIONAL_V,
        count: CANDIDATE_DEFS.length,
        tips_BG: 'edit/tips_bg.png',
        tips_x: 162 - slot.x,
        tips_y: 200 - slot.y,
        tips_width: 156,
        tips_margin: 8,
      })

      const selectedType = editGroup.getProperty(prop.CURRENT_TYPE)
      renderSlotComplication(slot, selectedType)
    }
  },

  onDestroy() {},
})
