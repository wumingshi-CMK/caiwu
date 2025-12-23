import request from './request'

export const getSubjectList = (subjectType) => {
  return request({
    url: '/account-subject/list',
    method: 'get',
    params: subjectType ? { subject_type: subjectType } : {}
  })
}

export const getSubjectTree = () => {
  return request({
    url: '/account-subject/tree',
    method: 'get'
  })
}

export const getSubject = (subjectId) => {
  return request({
    url: `/account-subject/${subjectId}`,
    method: 'get'
  })
}

export const createSubject = (data) => {
  return request({
    url: '/account-subject',
    method: 'post',
    data
  })
}

export const updateSubject = (subjectId, data) => {
  return request({
    url: `/account-subject/${subjectId}`,
    method: 'put',
    data
  })
}

export const deleteSubject = (subjectId) => {
  return request({
    url: `/account-subject/${subjectId}`,
    method: 'delete'
  })
}

